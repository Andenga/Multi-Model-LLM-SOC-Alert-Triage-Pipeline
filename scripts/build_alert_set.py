import json

from triageforge.detect import load_alerts

SETS = [('lab_atomic',    'data/alerts/atomic_alerts.json'),
        ('public_attack', 'data/alerts/attack_alerts.json'),
        ('lab_benign',    'data/alerts/benign_alerts.json')]

# Cap per rule so one noisy rule cannot dominate a class.
# Benign gets a higher cap to help reach roughly 70% benign.
MAX_PER_RULE = {'lab_atomic': 20, 'public_attack': 20, 'lab_benign': 40}

alerts, dropped = [], 0
for origin, path in SETS:
    seen = {}
    for a in load_alerts(path, origin=origin):
        seen[a.rule_title] = seen.get(a.rule_title, 0) + 1
        if seen[a.rule_title] > MAX_PER_RULE.get(origin, 20):
            dropped += 1
            continue
        alerts.append(a.model_dump())

for i, d in enumerate(alerts, 1):
    d['alert_id'] = 'A' + str(i).zfill(4)

with open('data/alerts/all_alerts.jsonl', 'w', encoding='utf-8') as f:
    for d in alerts:
        f.write(json.dumps(d) + '\n')
print(len(alerts), 'alerts written;', dropped, 'dropped by per-rule cap')
