import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from triageforge.context import build_context
from triageforge.models import Alert

if '--final' not in sys.argv:
    raise SystemExit('This reads the test split. Re-run with --final once everything is frozen.')
alerts = {a.alert_id: a for a in (Alert(**json.loads(line)) for line in
          Path('data/alerts/all_alerts.jsonl').read_text(encoding='utf-8').split('\n') if line)}
lab = pd.read_csv('data/labels.csv')
lab['text'] = [build_context(alerts[i], None, enrich_on=False) for i in lab.alert_id]
dev, test = lab[lab.split == 'dev'], lab[lab.split == 'test']
model = make_pipeline(TfidfVectorizer(token_pattern=r'[^\s\\]+'),
                      LogisticRegression(class_weight='balanced', max_iter=1000))
model.fit(dev.text, dev.label == 'true_positive')
pred, truth = model.predict(test.text), (test.label == 'true_positive').to_numpy()
print('missed', int((truth & ~pred).sum()), 'of', int(truth.sum()))
print('false-positive rate', round(float(pred[~truth].mean()), 3))
print('queue reduction', round(float(1 - pred.mean()), 3))