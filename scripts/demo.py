import json
from pathlib import Path

import requests

from triageforge import triage
from triageforge.context import build_context
from triageforge.enrich import build_frequency, enrich, load_assets, load_attack
from triageforge.guard import validate
from triageforge.models import Alert
from triageforge.policy import decide

URL = 'https://githubusercontent.com'
p = Path('data/attack/enterprise-attack.json')
if not p.exists():
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(requests.get(URL, timeout=120).content)

techniques, assets = load_attack(), load_assets()
alerts = [Alert(**json.loads(l)) for l in open('data/samples/sample_alerts.jsonl', encoding='utf-8')]
build_frequency(alerts)
system = open('prompts/v1_guarded.txt', encoding='utf-8').read()
for a in alerts:
    info = enrich(a, techniques, assets)
    ctx = build_context(a, info)
    v, stats, failed, raw = triage.ask(triage.PROVIDERS['mock'], system, '<alert_data>\n' + ctx + '\n</alert_data>', 'mock')
    problems = validate(v, ctx, set(techniques))
    print(a.alert_id, a.rule_title, '->', v.verdict, '->', decide(v, a.rule_level, info['asset'], problems))
