import pandas as pd

lab = pd.read_csv('data/labels.csv')
dev = lab[lab.split == 'dev']
tp = dev[dev.label == 'true_positive'].sample(min(10, (dev.label == 'true_positive').sum()), random_state=5)
fp = dev[dev.label == 'false_positive'].sample(min(15, (dev.label == 'false_positive').sum()), random_state=5)
amb = pd.read_csv('data/ambiguous.csv')
amb = amb.sample(min(5, len(amb)), random_state=5)
ids = pd.concat([tp.alert_id, fp.alert_id, amb.alert_id]).sample(frac=1, random_state=9)
ids.to_frame('alert_id').to_csv('eval/dev30.csv', index=False)
print(len(ids), 'alerts in eval/dev30.csv')
