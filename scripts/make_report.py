import html
import json
import sys

import pandas as pd

from triageforge.context import build_context
from triageforge.enrich import build_frequency, enrich, load_assets, load_attack
from triageforge.models import Alert

run_id = sys.argv[1]
wanted = sys.argv[2].split(',') if len(sys.argv) > 2 else None
res = pd.read_csv('eval/results/runs/' + run_id + '/results.csv').fillna('')
cfg = json.load(open('eval/results/runs/' + run_id + '/config.json', encoding='utf-8'))

everything = [Alert(**json.loads(l)) for l in open('data/alerts/all_alerts.jsonl', encoding='utf-8')]
build_frequency(everything)
by_id = {a.alert_id: a for a in everything}
techniques, assets = load_attack(), load_assets()
esc = html.escape

cards = []
for r in res.sort_values('decision', ascending=False).itertuples():
    if wanted and r.alert_id not in wanted:
        continue
    a = by_id[r.alert_id]
    ctx = build_context(a, enrich(a, techniques, assets))
    evidence = json.loads(r.evidence) if r.evidence else []
    actions = json.loads(r.recommended_actions) if r.recommended_actions else []
    cls = 'esc' if r.decision == 'escalate' else 'dep'
    cards.append(
        '<section class="card ' + cls + '">'
        '<h3>' + esc(a.alert_id) + ' &middot; ' + esc(a.rule_title) + '</h3>'
        '<p class="meta">rule level: ' + esc(a.rule_level) + ' &middot; asset: ' + esc(str(r.asset))
        + ' &middot; verdict: ' + esc(str(r.verdict)) + ' (' + esc(str(r.confidence)) + ')'
        + ' &middot; <b>decision: ' + esc(str(r.decision)) + '</b></p>'
        '<p>' + esc(str(r.reasoning)) + '</p>'
        '<p class="meta">Evidence cited:</p><ul>' + ''.join('<li><code>' + esc(e) + '</code></li>' for e in evidence) + '</ul>'
        '<p class="meta">Suggested actions:</p><ul>' + ''.join('<li>' + esc(x) + '</li>' for x in actions) + '</ul>'
        '<details><summary>What the model saw (scrubbed)</summary><pre>' + esc(ctx) + '</pre></details>'
        '</section>'
    )

page = (
    '<!doctype html><html><head><meta charset="utf-8"><title>TriageForge sample report</title>'
    '<meta name="viewport" content="width=device-width, initial-scale=1"><style>'
    ':root{color-scheme:light dark} body{font-family:system-ui,sans-serif;max-width:860px;margin:2rem auto;padding:0 1rem}'
    '.card{border:1px solid #8884;border-left-width:6px;border-radius:6px;padding:.5rem 1rem;margin:1rem 0}'
    '.esc{border-left-color:#d33}.dep{border-left-color:#3a3} .meta{opacity:.7;font-size:.9rem}'
    'pre{white-space:pre-wrap;word-break:break-all}</style></head><body>'
    '<h1>TriageForge sample report</h1><p class="meta">Run ' + esc(run_id) + ' &middot; model ' + esc(cfg['model'])
    + ' (digest ' + esc(str(cfg['model_identity'].get('digest'))[:12]) + '). Generated from lab data; '
    'no real hostnames or users. Verdicts are decision support, not final decisions.</p>'
    + ''.join(cards) + '</body></html>'
)
open('docs/report.html', 'w', encoding='utf-8').write(page)
print(len(cards), 'alerts written to docs/report.html')
