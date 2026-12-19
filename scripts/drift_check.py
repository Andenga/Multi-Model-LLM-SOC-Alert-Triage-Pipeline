import json
import sys
from pathlib import Path

from triageforge.manifest import model_identity, ollama_version

lock = json.loads(Path('eval/model_bench/locked_models.json').read_text(encoding='utf-8'))
bad = 0
if ollama_version() != lock['ollama_version']:
    print('OLLAMA VERSION CHANGED:', lock['ollama_version'], '->', ollama_version())
    bad += 1
for name, old in lock['models'].items():
    now = model_identity(name)
    for k in ('digest', 'quantization'):
        if now[k] != old[k]:
            print('DRIFT', name, k, str(old[k])[:12], '->', str(now[k])[:12])
            bad += 1
print('no drift' if not bad else str(bad) + ' differences')
sys.exit(1 if bad else 0)
