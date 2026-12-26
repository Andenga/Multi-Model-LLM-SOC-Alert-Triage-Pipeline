def test_package_imports():
    import triageforge

    assert triageforge


def test_run_config_validation():
    import pytest

    from triageforge.pipeline import RunConfig

    with pytest.raises(ValueError):
        RunConfig(system='full', provider='unknown', model='mock')
    with pytest.raises(ValueError):
        RunConfig(system='full', provider='mock', model='mock', threshold=1.5)


def test_atomic_json_write(tmp_path):
    from triageforge.pipeline import _write_json_atomic

    path = tmp_path / 'cache.json'
    _write_json_atomic(path, {'ok': True})
    assert path.read_text(encoding='utf-8') == '{"ok": true}'
