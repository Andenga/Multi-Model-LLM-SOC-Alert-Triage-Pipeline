import numpy as np
import pandas as pd

from eval.ensemble import evaluate, strategies
from triageforge import retrieval


def test_retrieval_excludes_own_group(monkeypatch):
    monkeypatch.setattr(retrieval, 'embed_texts', lambda texts, model='x': np.array([[1.0, 0.0]], dtype='float32'))
    meta = [
        {'alert_id': 'A1', 'group': 'g1', 'label': 'false_positive', 'text': 't'},
        {'alert_id': 'A2', 'group': 'g2', 'label': 'true_positive', 'text': 't'},
    ]
    r = retrieval.Retriever(np.array([[1.0, 0.0], [0.9, 0.1]], dtype='float32'), meta, 'x')
    got = r.query('q', exclude_ids=set(), exclude_groups={'g1'}, k=2)
    assert [g['alert_id'] for g in got] == ['A2']

def test_ensemble_keeps_high_rules_escalated():
    m = pd.DataFrame({
        'alert_id': ['a', 'b'], 'label': ['true_positive', 'false_positive'],
        'rule_level': ['high', 'low'], 'asset': ['medium', 'low'], 'group': ['g1', 'g2'],
    })
    for n in ('x', 'y'):
        m['decision_' + n] = ['escalate', 'deprioritize']
        m['verdict_' + n] = ['suspicious', 'likely_benign']
        m['confidence_' + n] = [0.5, 0.95]
        m['problems_' + n] = ['', '']
        m['wall_seconds_' + n] = [1.0, 1.0]
    res, _ = strategies(m, ['x', 'y'])
    assert (evaluate(m, res).invariant_violations == 0).all()
