"""Attach neighbouring events to existing alerts. Alert IDs do not change."""
import json
import shutil
from pathlib import Path

from triageforge.detect import attach_context_events
from triageforge.models import Alert

PATH = 'data/alerts/all_alerts.jsonl'
alerts = [Alert(**json.loads(line))
          for line in Path(PATH).read_text(encoding='utf-8').split('\n') if line]
shutil.copy(PATH, PATH + '.bak')
for folder in ('data/raw/atomic', 'data/raw/attack', 'data/raw/benign'):
    attach_context_events(alerts, raw_dir=folder, window_seconds=60, max_events=5)
with open(PATH, 'w', encoding='utf-8') as f:
    f.writelines(json.dumps(a.model_dump()) + '\n' for a in alerts)
print(sum(bool(a.context_events) for a in alerts), 'of', len(alerts), 'alerts have context')