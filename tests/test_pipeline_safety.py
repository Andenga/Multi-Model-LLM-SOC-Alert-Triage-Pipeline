from triageforge import triage
from triageforge.context import build_context
from triageforge.models import Alert
from triageforge.policy import decide


def make_alert():
    return Alert(alert_id='A1', timestamp='', host='DC01', rule_title='t', rule_level='high',
                 rule_tags=[], fields={'Image': 'x.exe'}, source_file='T1059.001_secret.evtx')

def test_context_has_no_source_file_or_hostname():
    ctx = build_context(make_alert(), {'attack': 'none', 'asset': 'critical', 'freq': 1})
    assert 'T1059' not in ctx and 'DC01' not in ctx

def test_context_does_not_fall_back_to_disallowed_fields():
    alert = make_alert().model_copy(update={'fields': {'Password': 'secret', 'ApiKey': 'do-not-send'}})
    ctx = build_context(alert, {'attack': 'none', 'asset': 'low', 'freq': 1})
    assert 'secret' not in ctx
    assert 'do-not-send' not in ctx

def test_context_masks_identity_fields():
    alert = make_alert().model_copy(update={'fields': {'User': 'alice@example.com', 'SubjectUserName': 'LAB\\alice'}})
    ctx = build_context(alert, {'attack': 'none', 'asset': 'low', 'freq': 1})
    assert 'alice@example.com' not in ctx
    assert 'LAB\\alice' not in ctx
    assert ctx.count('USER') >= 2

def test_context_sanitizes_rule_and_tag_text():
    alert = make_alert().model_copy(update={
        'rule_title': 'A' * 2000,
        'rule_tags': ['attack.t1059.001\x00'],
    })
    ctx = build_context(alert, {'attack': 'none', 'asset': 'low', 'freq': 1})
    assert '\x00' not in ctx
    assert len(ctx) < 4000

def test_gullible_model_cannot_deprioritize_critical_or_high():
    text, _ = triage.call_gullible('', '', '')
    v = triage.parse(text)
    assert decide(v, 'low', 'critical', []) == 'escalate'
    assert decide(v, 'high', 'low', []) == 'escalate'

def test_bad_json_returns_fallback():
    bad = lambda s, u, m, st=None: ('not json', {'in': 0, 'out': 0, 'sec': 0.0})
    v, _stats, failed, _raw = triage.ask(bad, '', '', 'x')
    assert failed and v.needs_human_review

def test_timeout_is_counted_not_raised():
    def boom(s, u, m, st=None):
        raise TimeoutError('slow')
    v, stats, failed, _raw = triage.ask(boom, '', '', 'x')
    assert failed and stats['error'].startswith('TimeoutError') and v.needs_human_review

def test_reasoning_tags_are_stripped_before_parsing():
    text = '<think>hmm</think>{"verdict":"suspicious","confidence":0.5,"severity":"low","evidence":[],"reasoning":"r","recommended_actions":[],"needs_human_review":true}'
    assert triage.parse(text).verdict == 'suspicious'

def test_parse_accepts_json_after_preface():
    text = 'preface <think>hidden</think> {"not_verdict": true} {"verdict":"likely_benign","confidence":0.9,"severity":"low","evidence":[],"reasoning":"ok","recommended_actions":[],"needs_human_review":false}'
    assert triage.parse(text).verdict == 'likely_benign'

def test_truncated_response_is_not_parsed():
    def truncated(s, u, m, st=None):
        return ('{"verdict":"likely_benign"', {'done_reason': 'length', 'in': 1, 'out': 1, 'sec': 0.1})
    v, stats, failed, _raw = triage.ask(truncated, '', '', 'x')
    assert failed
    assert v.needs_human_review
    assert stats['done_reason'] == 'length'