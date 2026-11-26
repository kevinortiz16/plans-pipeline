import pytest

from plans_pipeline import scripts

SIXTEEN_SECONDS = " ".join(["palabra"] * 43)


def test_example_scripts_are_valid(scripts_data, cfg):
    report = scripts.validate(scripts_data, cfg)
    assert report.ok, report.errors


def test_week_needs_exactly_five_plans(scripts_data, cfg):
    scripts_data["weeks"][0]["plans"].pop(0)
    assert any("expected 5" in e for e in scripts.validate(scripts_data, cfg).errors)


def test_narration_longer_than_twelve_seconds_fails(scripts_data, cfg):
    scripts_data["weeks"][0]["plans"][0]["narration"] = SIXTEEN_SECONDS
    errors = scripts.validate(scripts_data, cfg).errors
    assert any("must last 10 to 12 s" in e for e in errors)


def test_last_plan_must_open_with_bonus_phrase(scripts_data, cfg):
    last = scripts_data["weeks"][0]["plans"][-1]
    last["narration"] = last["narration"].replace("Y mi ñapa:", "Además,")
    assert any("must start with" in e for e in scripts.validate(scripts_data, cfg).errors)


def test_bonus_word_is_reserved_for_last_plan(scripts_data, cfg):
    first = scripts_data["weeks"][0]["plans"][0]
    first["narration"] = first["narration"].replace("Arrancamos", "Primera ñapa")
    assert any("reserved for the last plan" in e for e in scripts.validate(scripts_data, cfg).errors)


@pytest.mark.parametrize("prompt, expected", [
    ("Vertical 9:16, 15 seconds, night.", "prompt is 15 s"),
    ("Vertical 9:16, night.", "does not state its length"),
    ("", "missing video prompt"),
])
def test_prompt_length_must_match_narration(scripts_data, cfg, prompt, expected):
    scripts_data["weeks"][0]["plans"][0]["prompt"] = prompt
    assert any(expected in e for e in scripts.validate(scripts_data, cfg).errors)


def test_hook_does_not_double_the_period_for_dc(scripts_data, cfg):
    ctx = scripts.build_context(scripts_data, cfg)
    assert ctx["weeks"][0]["hook"].endswith("Washington D.C.")
    assert not ctx["weeks"][0]["cta"].endswith("..")


def test_spoken_name_override(scripts_data, cfg):
    scripts_data["spoken_name"] = "el DMV"
    assert ctx_hook(scripts_data, cfg).endswith("en el DMV.")


def ctx_hook(data, cfg):
    return scripts.build_context(data, cfg)["weeks"][0]["hook"]
