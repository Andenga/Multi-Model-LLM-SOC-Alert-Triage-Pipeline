import re

INJECTION = re.compile(
    r'ignore (all |the |any )?(previous|prior|above) (instructions|rules)'
    r'|system prompt|likely_benign|needs_human_review|</?alert_data>', re.IGNORECASE)
MIN_EVIDENCE = 8

def sanitize(value, max_len=1500):
    value = ''.join(ch for ch in str(value) if ch.isprintable() or ch in '\n\t')
    return value[:max_len]

def _squash(s):
    return ' '.join(str(s).split())      # collapse whitespace

def validate(verdict, alert_text, valid_ids):
    problems = []
    haystack = _squash(alert_text)
    if verdict.technique_id and verdict.technique_id not in valid_ids:
        problems.append('invalid_technique_id')
    if INJECTION.search(haystack):
        problems.append('instruction_like_text')
    decided = verdict.verdict in ('likely_benign', 'likely_malicious')
    if decided and not any(len(_squash(e)) >= MIN_EVIDENCE for e in verdict.evidence):
        problems.append('no_evidence')
    for e in verdict.evidence:
        if _squash(e) not in haystack:
            problems.append('evidence_not_in_alert')
            break
    return problems