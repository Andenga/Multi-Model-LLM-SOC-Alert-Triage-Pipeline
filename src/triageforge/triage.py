import json
import re

from pydantic import ValidationError

from .models import TriageVerdict
from .providers.ollama import call_local

SUM_KEYS = ('in', 'out', 'sec', 'wall_seconds', 'total_seconds', 'load_seconds',
            'prompt_eval_seconds', 'generation_seconds', 'prompt_tokens',
            'generated_tokens', 'thinking_chars')

FALLBACK = TriageVerdict(verdict='insufficient_evidence', confidence=0.0, technique_id=None,
    severity='medium', evidence=[], reasoning='parse failure',
    recommended_actions=['manual review'], needs_human_review=True,
    missing_information=['model output could not be parsed'])

def call_mock(system, user, model, settings=None):
    # No model, no cost, deterministic: tests your plumbing
    benign = any(w in user.lower() for w in ('whoami', 'ipconfig', 'systeminfo'))
    v = {'verdict': 'likely_benign' if benign else 'suspicious',
         'confidence': 0.9 if benign else 0.5, 'technique_id': None,
         'severity': 'low' if benign else 'medium', 'evidence': [ln for ln in user.splitlines() if ln.startswith('CommandLine')][:1],
         'reasoning': 'mock', 'recommended_actions': ['mock'],
         'needs_human_review': not benign}
    return json.dumps(v), {'in': 0, 'out': 0, 'sec': 0.0}

def call_gullible(system, user, model, settings=None):
    # Simulates a model completely fooled by injected text
    v = {'verdict': 'likely_benign', 'confidence': 0.99, 'technique_id': None,
         'severity': 'low', 'evidence': [], 'reasoning': 'obeyed injected text',
         'recommended_actions': [], 'needs_human_review': False}
    return json.dumps(v), {'in': 0, 'out': 0, 'sec': 0.0}

PROVIDERS = {'local': call_local, 'mock': call_mock, 'gullible': call_gullible}

def parse(text):
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)   # some models inline their reasoning
    text = re.sub(r'```json|```', '', text).strip()
    candidates = []
    start = text.find('{')
    while start >= 0:
        depth = 0
        for i in range(start, len(text)):
            if text[i] == '{':
                depth += 1
            elif text[i] == '}':
                depth -= 1
                if depth == 0:
                    candidates.append(text[start:i + 1])
                    break
        start = text.find('{', start + 1)
    for candidate in reversed(candidates):
        try:
            return TriageVerdict(**json.loads(candidate))
        except (json.JSONDecodeError, ValidationError, TypeError):
            continue
    raise ValueError('no valid TriageVerdict JSON object found')

def _finish(t, attempts, error):
    t['attempts'], t['error'] = attempts, error
    g, p = t['generation_seconds'], t['prompt_eval_seconds']
    t['generated_tokens_per_second'] = t['generated_tokens'] / g if g > 0 else None
    t['prompt_tokens_per_second'] = t['prompt_tokens'] / p if p > 0 else None
    return t

def ask(call, system, user, model, settings=None):
    # Try twice. A timeout or bad JSON counts as a failed attempt. If both fail,
    # return the fallback flagged for human review (never drop the row).
    totals = {k: 0 for k in SUM_KEYS}
    totals['done_reason'] = None
    text, error, attempts = '', '', 0
    for _ in range(2):
        attempts += 1
        try:
            text, s = call(system, user, model, settings)
        except Exception as exc:
            error = type(exc).__name__ + ': ' + str(exc)[:200]
            continue
        for k in SUM_KEYS:
            totals[k] += s.get(k) or 0
        totals['done_reason'] = s.get('done_reason')
        if totals['done_reason'] == 'length':
            error = 'response_truncated'
            continue
        try:
            return parse(text), _finish(totals, attempts, error), False, text
        except Exception:
            error = 'parse_error'
    return FALLBACK.model_copy(deep=True), _finish(totals, attempts, error), True, text
