import pytest

from plans_pipeline.config import ConfigError, load_config


def test_city_aliases_resolve_case_insensitively(cfg):
    assert cfg.city("dc")[0] == "DMV"
    assert cfg.city("Miami")[0] == "MIA"
    assert cfg.city("new-york")[1]["slug"] == "new-york"


def test_unknown_city_lists_known_ones(cfg):
    with pytest.raises(ConfigError, match="DMV, NYC, MIA"):
        cfg.city("LA")


def test_missing_theme_is_a_clear_error(cfg):
    with pytest.raises(ConfigError, match="julio"):
        cfg.theme("julio")


def test_user_config_overrides_only_what_it_sets(tmp_path):
    custom = tmp_path / "brand.yaml"
    custom.write_text('brand: {name: "MI MARCA"}\nscripts: {max_seconds: 15}\n', encoding="utf-8")
    cfg = load_config(custom)
    assert cfg["brand"]["name"] == "MI MARCA"
    assert cfg["brand"]["site"] == "example.com/planes"   # untouched default survives the merge
    assert cfg["scripts"]["max_seconds"] == 15
    assert cfg["scripts"]["min_seconds"] == 10
