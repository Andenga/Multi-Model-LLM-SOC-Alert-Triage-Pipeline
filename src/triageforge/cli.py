from platform import system

import typer
import yaml

from .pipeline import RunConfig, run

app = typer.Typer(help='TriageForge')

@app.callback()
def main():
    '''LLM-assisted SOC alert triage.'''

@app.command('run')
def run_cmd(
    provider: str = typer.Option('mock', help='mock | local | gullible'),
    model: str = typer.Option('mock'),
    system: str = typer.Option('full', help='naive | full | full_no_enrich | full_no_guards | full_retrieval'),
    split: str = typer.Option('dev', help='dev | dev30 | test | all'),
    limit: int = typer.Option(0),
    no_guards: bool = typer.Option(False, '--no-guards'),
    no_enrich: bool = typer.Option(False, '--no-enrich'),
    no_cache: bool = typer.Option(False, '--no-cache'),
    prompt: str = typer.Option('v1_guarded'),
    threshold: float = typer.Option(0.85),
    tag: str = typer.Option(''),
    repeat: int = typer.Option(1),
    retrieval: str = typer.Option('off', help='off | labels | nolabels'),
    k: int = typer.Option(3),
    embed_model: str = typer.Option('nomic-embed-text'),
    set_: list[str] = typer.Option([], '--set', help='inference override key=value, repeatable'),
    allow_drift: bool = typer.Option(False, '--allow-drift'),
    final: bool = typer.Option(False, '--final', help='required to touch the test split'),
):
    if split in ('test', 'all') and not final:
        typer.echo('Refusing to run on test without --final. Tune on dev only.')
        raise typer.Exit(code=1)
    overrides = {kv.split('=', 1)[0]: yaml.safe_load(kv.split('=', 1)[1]) for kv in set_}
    cfg = RunConfig(system=system, provider=provider, model=model, prompt=prompt,
                    enrich=not no_enrich and system != 'full_no_enrich',
                    guards=not no_guards and system != 'full_no_guards',
                    split=split, limit=limit,
                    use_cache=not no_cache, threshold=threshold, tag=tag, repeat=repeat,
                    overrides=overrides, retrieval=retrieval, k=k, embed_model=embed_model,
                    allow_drift=allow_drift)
    typer.echo('Run complete: ' + run(cfg))

