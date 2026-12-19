import pandas as pd

from eval.score import load, score


def merged(runs):
    out = None
    for n, rid in runs.items():
        d = load(rid)
        part = d[['alert_id', 'verdict', 'confidence', 'decision', 'problems', 'wall_seconds']].copy()
        part.columns = ['alert_id'] + [c + '_' + n for c in part.columns[1:]]
        if out is None:
            out = d[['alert_id', 'label', 'rule_level', 'asset', 'group', 'origin', 'true_technique']].merge(part, on='alert_id')
        else:
            out = out.merge(part, on='alert_id')
    return out


def strategies(m, names, threshold=0.85):
    small, large = names[0], names[-1]
    dep = pd.concat([m['decision_' + n] == 'deprioritize' for n in names], axis=1)
    benign = pd.concat([m['verdict_' + n] == 'likely_benign' for n in names], axis=1)
    res = {}
    for n in names:
        res['single:' + n] = (m['decision_' + n], m['wall_seconds_' + n])
    pick = lambda mask: pd.Series(['deprioritize' if x else 'escalate' for x in mask], index=m.index)
    res['all_agree'] = (pick(dep.all(axis=1)), sum(m['wall_seconds_' + n] for n in names))
    res['majority'] = (pick(dep.sum(axis=1) > len(names) / 2), sum(m['wall_seconds_' + n] for n in names))
    res['disagreement_escalation'] = (pick(dep.all(axis=1)), sum(m['wall_seconds_' + n] for n in names))
    small_dep = m['decision_' + small] == 'deprioritize'
    secs = m['wall_seconds_' + small] + small_dep * m['wall_seconds_' + large]
    res['cascade_confirm'] = (pick(small_dep & (m['decision_' + large] == 'deprioritize')), secs)
    unsure = ~((m['verdict_' + small] == 'likely_benign') & (m['confidence_' + small] >= threshold) & (m['problems_' + small].fillna('') == ''))
    res['cascade_route'] = (m['decision_' + large].where(unsure, m['decision_' + small]),
                            m['wall_seconds_' + small] + unsure * m['wall_seconds_' + large])
    if len(names) >= 3:
        spec = names[0]
        gen = [n for n in names if n != spec]
        general_dep = pd.concat([m['decision_' + n] == 'deprioritize' for n in gen], axis=1).any(axis=1)
        res['specialist_second_opinion'] = (pick(general_dep & (m['decision_' + spec] == 'deprioritize')),
                                            sum(m['wall_seconds_' + n] for n in names))
    flag = benign.any(axis=1) & ~benign.all(axis=1)
    return res, float(flag.mean())


def evaluate(m, res):
    rows = []
    for name, (decision, secs) in res.items():
        d = m.copy()
        d['decision'] = decision
        s = score(d)
        violations = int(((d.decision == 'deprioritize') & ((d.asset == 'critical') | d.rule_level.isin(['high', 'critical']))).sum())
        rows.append({
            'strategy': name, 'n': s['n'], 'missed': s['missed_attacks'], 'recall': round(s['recall'], 3),
            'fpr': round(s['fpr'], 3), 'queue_reduction': round(s['queue_reduction'], 3),
            'seconds_per_alert': round(float(secs.mean()), 2), 'invariant_violations': violations,
        })
    return pd.DataFrame(rows)
