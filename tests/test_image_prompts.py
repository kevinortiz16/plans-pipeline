from plans_pipeline import image_prompts


def test_example_prompts_are_valid(prompts_data, cfg):
    report = image_prompts.validate(prompts_data, cfg)
    assert report.ok, report.errors


def test_numbers_must_follow_guide_order(prompts_data, cfg):
    prompts_data["plans"][1]["n"] = 7
    assert any("1..N" in e for e in image_prompts.validate(prompts_data, cfg).errors)


def test_each_prompt_states_its_aspect_ratio(prompts_data, cfg):
    p = prompts_data["plans"][0]
    p["cover_prompt"] = p["cover_prompt"].replace("3:2", "16:9")
    assert any("aspect ratio 3:2" in e for e in image_prompts.validate(prompts_data, cfg).errors)


def test_prompts_must_forbid_text_and_logos(prompts_data, cfg):
    p = prompts_data["plans"][0]
    p["template_prompt"] = p["template_prompt"].replace("No text,", "").replace("no logos,", "")
    errors = image_prompts.validate(prompts_data, cfg).errors
    assert any("'no text'" in e for e in errors) and any("'no logos'" in e for e in errors)
