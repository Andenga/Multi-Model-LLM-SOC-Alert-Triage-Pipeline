# Sanitized Evidence

This folder contains the public, sanitized evidence subset for the lab.

The following values are intentionally synthetic or omitted:

- Hostnames
- User and account names
- User profile paths
- Process, logon, and registry GUIDs
- Process and parent-process IDs
- File hashes
- Source EVTX filenames
- Full timestamps

The original private evidence remains outside this curated subset.

## Public evidence

- `scary_benign_examples.json`: three benign lab alerts with only the fields needed to explain false-positive behavior.
- `benign_alert_summary.csv`: aggregate rule-title counts.
