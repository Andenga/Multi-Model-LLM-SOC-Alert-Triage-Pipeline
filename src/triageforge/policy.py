def decide(verdict, rule_level, asset, problems, threshold=0.85):
    if verdict.verdict == 'insufficient_evidence':
        return 'escalate'          # "I don't know" always goes to a person
    if problems or verdict.needs_human_review:
        return 'escalate'
    if asset == 'critical' or rule_level in ('high', 'critical'):
        return 'escalate'
    if verdict.verdict == 'likely_benign' and verdict.confidence >= threshold:
        return 'deprioritize'      # lower priority, never delete
    return 'escalate'
