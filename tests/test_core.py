from pydantic import ValidationError

from triageforge.enrich import technique_ids_from_tags
from triageforge.guard import validate
from triageforge.models import TriageVerdict
from triageforge.policy import decide


def verdict(**kw):
    base = {
        'verdict': 'likely_benign',
        'confidence': 0.99,
        'technique_id': None,
        'severity': 'low',
        'evidence': [],
        'reasoning': 'r',
        'recommended_actions': [],
        'needs_human_review': False,
    }
    base.update(kw)
    return TriageVerdict(**base)

def test_tags_to_ids():
    assert technique_ids_from_tags(['attack.t1059.001']) == ['T1059.001']

def test_validate_flags_fake_technique():
    assert 'invalid_technique_id' in validate(verdict(technique_id='T9999'), 'text', {'T1059'})

def test_validate_flags_invented_evidence():
    assert 'evidence_not_in_alert' in validate(verdict(evidence=['not here']), 'some text', set())

def test_validate_tolerates_whitespace_changes():
    assert validate(verdict(verdict='suspicious', evidence=['a b']), 'a\n  b', set()) == []

def test_never_deprioritize_critical_or_high():
    v = verdict()
    assert decide(v, 'low', 'critical', []) == 'escalate'
    assert decide(v, 'high', 'low', []) == 'escalate'
    assert decide(v, 'low', 'low', []) == 'deprioritize'

def test_verdict_rejects_extra_fields():
    try:
        verdict(unexpected='accepted')
    except ValidationError:
        return
    raise AssertionError('unexpected verdict fields must be rejected')
