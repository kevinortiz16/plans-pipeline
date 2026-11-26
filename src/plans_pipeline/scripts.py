"""Weekly video scripts: a teleprompter PDF and a PDF of text-to-video prompts (Seedance 2.0 mini)."""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .config import FONTS_DIR, TEMPLATES_DIR, Config, ConfigError
from .guide import Report
from .text import count_words, date_range_es, spoken_seconds, with_period

PROMPT_SECONDS = re.compile(r"(\d+)\s*seconds")


def prompt_seconds(prompt: str) -> int | None:
    match = PROMPT_SECONDS.search(prompt or "")
    return int(match.group(1)) if match else None


def validate(data: dict, cfg: Config) -> Report:
    """Rules every weekly video must follow before it is recorded."""
    rules = cfg["scripts"]
    wps, lo, hi = rules["words_per_second"], rules["min_seconds"], rules["max_seconds"]
    opener = rules["bonus_opener"].lower()
    bonus_word = opener.split()[-1]
    report = Report()
    weeks = data.get("weeks") or []
    if not weeks:
        report.errors.append("No weeks in the file.")
    for w, week in enumerate(weeks, start=1):
        plans = week.get("plans") or []
        if len(plans) != rules["plans_per_week"]:
            report.errors.append(f"Week {w}: has {len(plans)} plans; expected {rules['plans_per_week']}.")
        for i, plan in enumerate(plans, start=1):
            text = plan.get("narration", "")
            secs = spoken_seconds(text, wps)
            if not (lo - 0.5 <= secs <= hi + 0.5):
                report.errors.append(f"Week {w}, plan {i} ({plan.get('title')}): ~{secs} s "
                                     f"({count_words(text)} words); must last {lo} to {hi} s.")
            is_last = i == len(plans)
            if is_last and not text.strip().lower().startswith(opener):
                report.errors.append(f"Week {w}: the last plan must start with \"{rules['bonus_opener']}\".")
            if not is_last and bonus_word in text.lower():
                report.errors.append(f"Week {w}, plan {i}: \"{bonus_word}\" is reserved for the last plan.")
            video_secs = prompt_seconds(plan.get("prompt", ""))
            if not plan.get("prompt"):
                report.errors.append(f"Week {w}, plan {i}: missing video prompt.")
            elif video_secs is None:
                report.errors.append(f"Week {w}, plan {i}: the prompt does not state its length (e.g. '12 seconds').")
            elif abs(video_secs - secs) > rules["tolerance_seconds"]:
                report.errors.append(f"Week {w}, plan {i}: prompt is {video_secs} s but narration is ~{secs} s.")
    return report


def build_context(data: dict, cfg: Config) -> dict:
    rules = cfg["scripts"]
    wps = rules["words_per_second"]
    code, city = cfg.city(data["city"])
    spoken = data.get("spoken_name") or city["spoken_name"]
    hook = with_period(rules["hook"].format(city=spoken))
    cta = with_period(rules["cta"].format(city=spoken))
    opener_len = len(rules["bonus_opener"])
    weeks = []
    for week in data["weeks"]:
        start, end = dt.date.fromisoformat(week["start"]), dt.date.fromisoformat(week["end"])
        plans = []
        for plan in week["plans"]:
            plan = dict(plan)
            plan["seconds"] = spoken_seconds(plan["narration"], wps)
            plan["video_seconds"] = prompt_seconds(plan.get("prompt", "")) or round(plan["seconds"])
            text = plan["narration"]
            if text.lower().startswith(rules["bonus_opener"].lower()):
                plan["narration_opener"], plan["narration_rest"] = text[:opener_len], text[opener_len:]
            else:
                plan["narration_opener"], plan["narration_rest"] = "", text
            plans.append(plan)
        hook_s, cta_s = spoken_seconds(hook, wps), spoken_seconds(cta, wps)
        weeks.append({"range": date_range_es(start, end), "plans": plans, "hook": hook, "cta": cta,
                      "hook_seconds": hook_s, "cta_seconds": cta_s,
                      "total_seconds": round(hook_s + cta_s + sum(p["seconds"] for p in plans))})
    return {"fonts": FONTS_DIR.as_uri(), "code": code, "city": city, "accent": city["palette"]["accent"],
            "display_name": city["display_name"], "brand": cfg["brand"], "rules": rules,
            "month": data["month"].lower(), "year": data["year"], "weeks": weeks}


def render(data_path: Path, cfg: Config, out_dir: Path | None = None) -> tuple[list[Path], Report]:
    from weasyprint import HTML

    data = json.loads(Path(data_path).read_text(encoding="utf-8"))
    report = validate(data, cfg)
    if not report.ok:
        raise ConfigError("; ".join(report.errors))
    ctx = build_context(data, cfg)
    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR), autoescape=True)
    out_dir = Path(out_dir) if out_dir else Path(data_path).parent
    suffix = f"{ctx['code'].lower()}-{ctx['month']}-{ctx['year']}.pdf"
    outputs = []
    for template, prefix in (("teleprompter.html", "guion-teleprompter-"), ("video_prompts.html", "prompts-video-")):
        path = out_dir / (prefix + suffix)
        HTML(string=env.get_template(template).render(**ctx), base_url=str(TEMPLATES_DIR)).write_pdf(path)
        outputs.append(path)
    return outputs, report
