# Detection Tuning Findings

**Historical findings:** The recorded holdout used the earlier split. Revalidate these hypotheses against the source-isolated development and test data before changing detection rules.

The recorded Gemma4 holdout run escalated 100 false positives. The main operational need is to reduce routine-administrative false escalations without suppressing true attacks.

The following are engineering hypotheses based on recorded results. They are not approved production Sigma changes.

| Area | Observation | Proposed next investigation |
| --- | --- | --- |
| Local account discovery | Routine inventory commands were frequently escalated | Require remote/session context or correlate with multiple discovery actions |
| Broad shell or scripting parent-child rules | Legitimate developer and build activity may resemble execution | Add narrowly verified toolchain exclusions only after independent validation |
| `systeminfo` execution | Single host inventory commands produced false escalations | Consider informational severity or require a burst or unusual parent |
| `net.exe` account and group discovery | Administrative health scripts generated noise | Add organization-specific admin profiles or session correlation |
| `hostname.exe` execution | Isolated inventory executions created false escalations | Convert to a low-level or correlated detection |
| Scheduled-task creation | Administrative maintenance tasks caused false escalations | Correlate task target, parent, user context, and signed binary status |

Rule changes must be tested against new independent benign and attack telemetry. The frozen holdout split should not be used to tune Sigma rules.