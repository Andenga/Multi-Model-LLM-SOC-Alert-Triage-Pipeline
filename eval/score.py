import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.metrics import average_precision_score


def load(run_id):
    res = pd.read_csv('eval/results/runs/' + run_id + '/results.csv')
    lab = pd.read_csv('data/labels.csv')[['alert_id', 'label', 'true_technique', 'origin', 'group']]
    return res.merge(lab, on='alert_id')


def score(df, col='decision'):
    y = (df.label == 'true_positive').to_numpy()
    p = (df[col] == 'escalate').to_numpy()
    tp, fp = int((y & p).sum()), int((~y & p).sum())
    fn, tn = int((y & ~p).sum()), int((~y & ~p).sum())
    div = lambda a, b: a / b if b else float('nan')
    prec, rec = div(tp, tp + fp), div(tp, tp + fn)
    return {
        'n': len(df), 'tp': tp, 'fp': fp, 'fn': fn, 'tn': tn,
        'precision': prec, 'recall': rec,
        'f1': div(2 * prec * rec, prec + rec) if tp else 0.0,
        'fpr': div(fp, fp + tn), 'queue_reduction': 1 - p.mean(), 'missed_attacks': fn,
    }


def bootstrap_ci(df, metric, col='decision', n=2000, seed=0):
    rng = np.random.default_rng(seed)
    vals = [
        score(df.sample(len(df), replace=True, random_state=int(rng.integers(1_000_000_000))), col)[metric]
        for _ in range(n)
    ]
    return tuple(np.nanpercentile(vals, [2.5, 97.5]))


def grouped_bootstrap_ci(df, metric, col='decision', n=1000, seed=0):
    rng = np.random.default_rng(seed)
    parts = {g: d for g, d in df.groupby('group')}
    names = list(parts)
    vals = [
        score(pd.concat([parts[g] for g in rng.choice(names, size=len(names), replace=True)]), col)[metric]
        for _ in range(n)
    ]
    return tuple(np.nanpercentile(vals, [2.5, 97.5]))


def risk_score(df):
    out = []
    for r in df.itertuples():
        if r.verdict == 'insufficient_evidence':
            out.append(0.5)
        elif r.verdict == 'likely_benign':
            out.append(0.33 * (1 - r.confidence))
        elif r.verdict == 'suspicious':
            out.append(0.33 + 0.33 * r.confidence)
        else:
            out.append(0.66 + 0.34 * r.confidence)
    return np.array(out)


def pr_auc(df):
    y = (df.label == 'true_positive').to_numpy()
    return float(average_precision_score(y, risk_score(df))) if y.any() else float('nan')


def mcnemar(a, b, col='decision'):
    m = a.merge(b, on='alert_id', suffixes=('_a', '_b'))
    y = m.label_a == 'true_positive'
    ok_a = (m[col + '_a'] == 'escalate') == y
    ok_b = (m[col + '_b'] == 'escalate') == y
    b_only, c_only = int((ok_a & ~ok_b).sum()), int((~ok_a & ok_b).sum())
    p = binomtest(b_only, b_only + c_only, 0.5).pvalue if (b_only + c_only) else 1.0
    return b_only, c_only, p


def technique_ok(t, g):
    t, g = str(t), str(g)
    return t not in ('nan', 'None') and (t == g or g.startswith(t + '.') or t.startswith(g + '.'))


def _test_alerts():
    al = pd.read_json('data/alerts/all_alerts.jsonl', lines=True)
    lab = pd.read_csv('data/labels.csv')
    df = al.merge(lab, on='alert_id', suffixes=('', '_l'))
    return df[(df.split == 'test') & (df.label != 'ambiguous')].copy()


def baseline(min_level='medium'):
    order = {'informational': 0, 'low': 1, 'medium': 2, 'high': 3, 'critical': 4}
    df = _test_alerts()
    df['decision'] = np.where(df.rule_level.map(order).fillna(0) >= order[min_level], 'escalate', 'deprioritize')
    return df


def escalate_everything():
    df = _test_alerts()
    df['decision'] = 'escalate'
    return df


def precision_at(prev, r, f):
    return (r * prev) / (r * prev + f * (1 - prev))


def abstention(df):
    said_idk = df.verdict == 'insufficient_evidence'
    answered = df[~said_idk]
    correct = (answered.verdict == 'likely_benign') == (answered.label == 'false_positive')
    return {'abstention_rate': float(said_idk.mean()), 'answered': len(answered),
            'accuracy_when_answered': float(correct.mean()) if len(answered) else float('nan')}
