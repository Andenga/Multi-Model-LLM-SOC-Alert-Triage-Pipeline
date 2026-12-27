import re

from .guard import sanitize

# Keep only informative fields. Adjust this list to what you saw in Stage 4.
ALLOWED = ['Image', 'CommandLine', 'ParentImage', 'ParentCommandLine', 'User',
           'TargetFilename', 'TargetObject', 'DestinationIp', 'DestinationPort',
           'ScriptBlockText', 'NewProcessName', 'SubjectUserName']
IDENTITY_FIELDS = {'User', 'SubjectUserName'}

BS = chr(92)   # a backslash, written this way to avoid escaping headaches

def normalize(text, host):
    if host:
        text = text.replace(host, 'HOST')
    pattern = '(?i)(C:' + re.escape(BS) + 'Users' + re.escape(BS) + ')[^' + re.escape(BS) + ']+'
    return re.sub(pattern, lambda m: m.group(1) + 'USER', text)

def build_context(alert, info, enrich_on=True):
    keep = {k: v for k, v in alert.fields.items() if k in ALLOWED}
    lines = []
    for key, value in keep.items():
        text = 'USER' if key in IDENTITY_FIELDS else normalize(str(value), alert.host)
        lines.append(key + ': ' + sanitize(text))
    rule_title = sanitize(normalize(alert.rule_title, alert.host))
    tags = sanitize(normalize(', '.join(alert.rule_tags), alert.host))
    head = ('Rule: ' + rule_title + ' (level: ' + sanitize(alert.rule_level) + ')\n'
            + 'Tags: ' + tags + '\n')
    if enrich_on:
        head += ('ATT&CK: ' + info['attack'] + '\nAsset criticality: ' + info['asset']
                 + '\nTimes this rule fired on this host: ' + str(info['freq']) + '\n')
    if alert.context_events:
        head += 'Nearby events:\n' + '\n'.join(
            sanitize(normalize(e, alert.host), 300) for e in alert.context_events[:5]) + '\n'
    return head + '\n'.join(lines)
