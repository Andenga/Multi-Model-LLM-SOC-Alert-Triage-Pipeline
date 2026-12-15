import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

df = pd.read_pickle('data/alerts/labels_draft.pkl')
df[df.label == 'ambiguous'].to_csv('data/ambiguous.csv', index=False)
df = df[~df.label.isin(['ambiguous', 'needs_review'])].copy()

# Use test_size=0.6 (or 0.7 if total alerts < 200)
gss = GroupShuffleSplit(n_splits=1, test_size=0.6, random_state=42)
dev_i, test_i = next(gss.split(df, groups=df['group']))
df['split'] = 'dev'
df.iloc[test_i, df.columns.get_loc('split')] = 'test'

print(pd.crosstab(df.label, df.split, margins=True))
print(pd.crosstab(df.origin, df.split))

cols = ['alert_id', 'label', 'true_technique', 'split', 'origin', 'profile', 'label_source', 'group', 'notes']
df[cols].to_csv('data/labels.csv', index=False)
