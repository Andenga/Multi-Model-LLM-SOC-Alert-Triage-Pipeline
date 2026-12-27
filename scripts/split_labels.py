from pathlib import Path

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

df = pd.read_pickle('data/alerts/labels_draft.pkl')
df[df.label == 'ambiguous'].to_csv('data/ambiguous.csv', index=False)
df = df[~df.label.isin(['ambiguous', 'needs_review'])].copy()

# Split by source file so development and holdout cannot share raw evidence files.
# The test-side branch is selected reproducibly, never by alert ID or group.
gss = GroupShuffleSplit(n_splits=1, test_size=0.44, random_state=42)
dev_i, test_i = next(gss.split(df, groups=df['source_file']))
df['split'] = 'dev'
df.iloc[test_i, df.columns.get_loc('split')] = 'test'

# Campaign grouping follows the raw source file; this prevents otherwise identical
# benign-hour or atomic labels from appearing in both development and holdout.
df['group'] = df['source_file'].map(lambda p: Path(str(p)).name)

print(pd.crosstab(df.label, df.split, margins=True))
print(pd.crosstab(df.origin, df.split))

cols = ['alert_id', 'label', 'true_technique', 'split', 'origin', 'profile', 'label_source', 'group', 'notes']
df[cols].to_csv('data/labels.csv', index=False)
