import hashlib
import json
import os
import platform
import subprocess
import tempfile
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from pydantic import ValidationError

from . import manifest, triage
from .context import build_context
from .enrich import build_frequency, enrich, load_assets, load_attack
from .guard import validate
from .models import Alert, TriageVerdict
from .policy import decide
from .providers.ollama import settings_for


@dataclass
class RunConfig:
    system: str            # naive | full | full_no_enrich | full_no_guards | full_retrieval ...
    provider: str
    model: str
    prompt: str = 'v1_guarded'
    enrich: bool = True
    guards: bool = True
    split: str = 'dev'     # dev | dev30 | test | all
    limit: int = 0
    use_cache: bool = True
    threshold: float = 0.85
    tag: str = ''          # groups runs of one experiment (for example 'bench1')
    repeat: int = 1
    overrides: dict = field(default_factory=dict)   # per-run inference overrides
    retrieval: str = 'off'  # off | labels | nolabels
    k: int = 3
    embed_model: str = 'nomic-embed-text'
    allow_drift: bool = False

    def __post_init__(self):
        if self.provider not in {'mock', 'local', 'gullible'}:
            raise ValueError('provider must be mock, local, or gullible')
        if self.system not in {'naive', 'full', 'full_no_enrich', 'full_no_guards', 'full_retrieval'}:
            raise ValueError('invalid system/prompt configuration')
        if self.split not in {'dev', 'dev30', 'test', 'all'}:
            raise ValueError('split must be dev, dev30, test, or all')
        if self.retrieval not in {'off', 'labels', 'nolabels'}:
            raise ValueError('retrieval must be off, labels, or nolabels')
        if not 0 <= self.threshold <= 1:
            raise ValueError('threshold must be between 0 and 1')
        if self.limit < 0 or self.k < 1 or self.repeat < 1:
            raise ValueError('limit, k, and repeat must be non-negative/positive')

def git(path, *args):
    try:
        return subprocess.check_output(['git', '-C', path, *args], text=True).strip()
    except Exception:
        return 'unknown'

def _write_json_atomic(path, value):
    fd, temp_name = tempfile.mkstemp(prefix=path.name + '.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(value, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise

def pick_ids(split):
    if split == 'dev30':
        return list(pd.read_csv('eval/dev30.csv', usecols=['alert_id']).alert_id)
    labels = pd.read_csv('data/labels.csv', usecols=['alert_id', 'split'])   # IDs only, no labels
    if split == 'all':
        return list(labels.alert_id)
    return list(labels[labels.split == split].alert_id)

    

def run(cfg):
    now = datetime.now(UTC)
    run_id = (now.strftime('%Y%m%d_%H%M%S_%f') + '_' + cfg.system + '_'
              + cfg.model.replace(':', '-').replace('/', '-') + '_' + cfg.split + '_r' + str(cfg.repeat))
    out = Path('eval/results/runs') / run_id
    out.mkdir(parents=True)
    system = Path('prompts/' + cfg.prompt + '.txt').read_text(encoding='utf-8')
    wrap = cfg.system != 'naive'            # naive = no <alert_data> wrapper
    techniques, assets = load_attack(), load_assets()
    valid_ids = set(techniques)

    local = cfg.provider == 'local'
    settings = settings_for(cfg.model, cfg.overrides) if local else {}
    identity = manifest.model_identity(cfg.model) if local else {}
    if local and not cfg.allow_drift:
        manifest.check_lock(identity)         # refuses to run if the digest changed

    wanted = set(pick_ids(cfg.split))
    everything = [Alert(**json.loads(l)) for l in open('data/alerts/all_alerts.jsonl', encoding='utf-8')]
    build_frequency(everything)
    alerts = [a for a in everything if a.alert_id in wanted]
    if cfg.limit:
        alerts = alerts[:cfg.limit]

    retriever, groups = None, {}
    if cfg.retrieval != 'off':
        from .retrieval import Retriever, reference_block  # added in Stage 10B
        retriever = Retriever.load(cfg.embed_model)
        groups = dict(pd.read_csv('data/labels.csv', usecols=['alert_id', 'group']).values)

    call = triage.PROVIDERS[cfg.provider]
    cache = Path('.cache')
    cache.mkdir(exist_ok=True)
    sig = json.dumps({
        'settings': settings,
        'digest': identity.get('digest'),
        'pipeline_version': '3',
        'prompt': cfg.prompt,
        'prompt_sha256': manifest.sha256_file('prompts/' + cfg.prompt + '.txt'),
        'alerts_sha256': manifest.sha256_file('data/alerts/all_alerts.jsonl'),
        'labels_sha256': manifest.sha256_file('data/labels.csv'),
        'enrich': cfg.enrich,
        'guards': cfg.guards,
        'threshold': cfg.threshold,
        'retrieval': cfg.retrieval,
        'k': cfg.k,
        'embed_model': cfg.embed_model,
        'schema_sha256': manifest.sha256_file('config/json_schema_v1.json'),
        'guard_sha256': manifest.sha256_file('src/triageforge/guard.py'),
        'policy_sha256': manifest.sha256_file('src/triageforge/policy.py'),
        'context_sha256': manifest.sha256_file('src/triageforge/context.py'),
    }, sort_keys=True)
    warmed, mem, rows, raws = not local, {}, [], []
    const = {'run_id': run_id, 'tag': cfg.tag, 'repeat_number': cfg.repeat, 'model_name': cfg.model,
             'model_digest': identity.get('digest'), 'quantization': identity.get('quantization'),
             'prompt_version': cfg.prompt, 'temperature': settings.get('temperature'),
             'seed': settings.get('seed'), 'num_ctx': settings.get('num_ctx'),
             'num_predict': settings.get('num_predict')}
    const['model_id'] = cfg.model + '@' + str(identity.get('digest') or 'none')[:12]

    for a in alerts:
        info = enrich(a, techniques, assets)
        ctx = build_context(a, info, cfg.enrich)
        body, refs = ctx, []
        if retriever:
            qtext = build_context(a, info, enrich_on=False)       # same text builder as the index
            refs = retriever.query(qtext, exclude_ids={a.alert_id},
                                   exclude_groups={groups.get(a.alert_id)}, k=cfg.k)
            body = ctx + '\n' + reference_block(refs, show_labels=cfg.retrieval == 'labels')
        user = '<alert_data>\n' + body + '\n</alert_data>' if wrap else body
        key = cache / (hashlib.sha256((cfg.provider + '|' + cfg.model + '|' + sig + '|' + system + '|' + user)
                                      .encode()).hexdigest() + '.json')

        if cfg.use_cache and key.exists():
            try:
                c = json.loads(key.read_text(encoding='utf-8'))
                v = TriageVerdict.model_validate(c['v'])
                if not isinstance(c['stats'], dict) or not isinstance(c['failed'], bool):
                    raise TypeError('invalid cache metadata')
                stats, failed, raw, cached = c['stats'], c['failed'], c.get('raw', ''), True
            except (OSError, json.JSONDecodeError, KeyError, TypeError, ValidationError, ValueError):
                c = None
                v = None
                cached = False
        else:
            cached = False

        if not cfg.use_cache or not key.exists() or cached is False:
            if not warmed:                                   # one unscored warm-up call
                try:
                    call(system, 'Reply with {}', cfg.model, settings)
                except Exception:
                    pass
                warmed = True
            v, stats, failed, raw = triage.ask(call, system, user, cfg.model, settings)
            cached = False
            _write_json_atomic(key, {'v': v.model_dump(), 'stats': stats, 'failed': failed, 'raw': raw})
            if local and not mem:
                mem = manifest.loaded_memory(cfg.model)

        problems = validate(v, ctx, valid_ids)       # ALWAYS computed; evidence must come from the alert, never from references
        llm_only = 'deprioritize' if v.verdict == 'likely_benign' else 'escalate'
        llm_only = 'deprioritize' if v.verdict == 'likely_benign' else 'escalate'
        if v.verdict == 'insufficient_evidence':
            v.needs_human_review = True
        if cfg.guards:
            if problems:
                v.needs_human_review = True
            decision = decide(v, a.rule_level, info['asset'], problems, cfg.threshold)
        else:
            decision = llm_only

        print(len(rows)+1, len(alerts), a.alert_id, v.verdict, round(v.confidence, 2), flush=True)
        rows.append(dict(const, alert_id=a.alert_id, verdict=v.verdict, confidence=v.confidence,
            technique=v.technique_id, severity=v.severity, needs_human_review=v.needs_human_review,
            rule_level=a.rule_level, asset=info['asset'], problems=';'.join(problems),
            evidence_valid='evidence_not_in_alert' not in problems,
            llm_only=llm_only, decision=decision, parse_failed=failed, cached=cached,
            attempts=stats.get('attempts'), error=stats.get('error'), done_reason=stats.get('done_reason'),
            prompt_tokens=stats.get('prompt_tokens'), generated_tokens=stats.get('generated_tokens'),
            wall_seconds=stats.get('wall_seconds'), load_seconds=stats.get('load_seconds'),
            prompt_eval_seconds=stats.get('prompt_eval_seconds'),
            generation_seconds=stats.get('generation_seconds'),
            generated_tokens_per_second=stats.get('generated_tokens_per_second'),
            thinking_chars=stats.get('thinking_chars'),
            neighbors=json.dumps([r['alert_id'] for r in refs]),
            top_similarity=refs[0]['sim'] if refs else None,
            reasoning=v.reasoning, evidence=json.dumps(v.evidence),
            recommended_actions=json.dumps(v.recommended_actions),
            missing_information=json.dumps(v.missing_information)))
        raws.append({'alert_id': a.alert_id, 'raw': raw})

    pd.DataFrame(rows).to_csv(out / 'results.csv', index=False)
    with open(out / 'raw_responses.jsonl', 'w', encoding='utf-8') as f:
        f.writelines(json.dumps(r) + '\n' for r in raws)
    meta = dict(asdict(cfg), run_id=run_id, date_utc=now.isoformat(),
                repo_commit=git('.', 'rev-parse', 'HEAD'),
                sigma_commit=git('C:/tools/sigma', 'rev-parse', 'HEAD'),
                labels_tag='labels-v1', python=platform.python_version(), platform=platform.platform(),
                n_alerts=len(rows), model_identity=identity, settings=settings, memory=mem,
                ollama_version=manifest.ollama_version() if local else None,
                prompt_sha256=manifest.sha256_file('prompts/' + cfg.prompt + '.txt'),
                schema_version='v1', schema_sha256=manifest.sha256_file('config/json_schema_v1.json'),
                alerts_sha256=manifest.sha256_file('data/alerts/all_alerts.jsonl'),
                labels_sha256=manifest.sha256_file('data/labels.csv'),
                requirements_sha256=manifest.sha256_file('requirements.txt'))
    json.dump(meta, open(out / 'config.json', 'w'), indent=2)
    if cfg.split in ('test', 'all'):
        open('eval/test_runs.log', 'a').write(run_id + '\n')
    return run_id