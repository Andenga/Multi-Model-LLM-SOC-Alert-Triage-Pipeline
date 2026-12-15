import pandas as pd
lab = pd.read_csv('data/labels.csv')
print(pd.crosstab(lab.label, lab.split, margins=True))
print(pd.crosstab(lab.origin, lab.label))
print(pd.crosstab(lab.profile, lab.label))
print(lab[lab.label == 'true_positive'].true_technique.value_counts())
