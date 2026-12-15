import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from triageforge.context import build_context
from triageforge.enrich import build_frequency, enrich, load_assets, load_attack
from triageforge.manifest import model_identity, sha256_file
from triageforge.models import Alert
from triageforge.retrieval import embed_texts

model = sys.argv[1] if len(sys.argv) > 1 else 'nomic-embed-text'
lab = pd.read_csv('data/labels.csv')
dev = lab[lab.split == 'dev']
everything = [Alert(**json.loads(l)) for l in open('data/alerts/all_alerts.jsonl', encoding='utf-8')]
build_frequency(everything)
by_id = {a.alert_id: a for a in everything}
tech, assets = load_attack(), load_assets()

texts, meta = [], []
for r in dev.itertuples():
    a = by_id[r.alert_id]
    t = build_context(a, enrich(a, tech, assets), enrich_on=False)
    texts.append(t)
    meta.append({'alert_id': r.alert_id, 'label': r.label, 'group': r.group, 'text': t,
                 'true_technique': None if pd.isna(r.true_technique) else r.true_technique})
vecs = embed_texts(texts, model)
d = Path('data/embeddings') / model.replace(':', '-')
d.mkdir(parents=True, exist_ok=True)
np.save(d / 'vectors.npy', vecs)
(d / 'meta.json').write_text(json.dumps(meta), encoding='utf-8')
(d / 'manifest.json').write_text(json.dumps({
    'created_utc': datetime.now(UTC).isoformat(), 'embedding_model': model_identity(model),
    'dimension': int(vecs.shape[1]), 'n_vectors': len(meta), 'text_version': 1, 'split': 'dev',
    'alerts_sha256': sha256_file('data/alerts/all_alerts.jsonl'),
    'labels_sha256': sha256_file('data/labels.csv')}, indent=2), encoding='utf-8')
print(len(meta), 'vectors,', vecs.shape[1], 'dimensions')
