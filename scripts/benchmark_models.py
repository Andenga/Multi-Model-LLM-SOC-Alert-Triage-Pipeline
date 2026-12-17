import argparse

import yaml

from triageforge.manifest import model_identity
from triageforge.pipeline import RunConfig, run

p = argparse.ArgumentParser()
p.add_argument('--split', default='dev')
p.add_argument('--repeats', type=int, default=3)
p.add_argument('--tag', required=True)
p.add_argument('--temps', default='')
p.add_argument('--models', default='config/models.yaml')
args = p.parse_args()
if args.split in ('test', 'all'):
    raise SystemExit('benchmarks never touch the test split')

models = [m for m in yaml.safe_load(open(args.models, encoding='utf-8'))['models'] if m.get('enabled')]
for m in models:
    model_identity(m['name'])
temps = [float(t) for t in args.temps.split(',')] if args.temps else [None]

for r in range(1, args.repeats + 1):
    for m in models[r - 1:] + models[:r - 1]:
        for t in temps:
            ov = {} if t is None else {'temperature': t}
            rid = run(RunConfig(system='full', provider='local', model=m['name'], split=args.split,
                                use_cache=False, tag=args.tag, repeat=r, overrides=ov))
            print(rid, flush=True)
