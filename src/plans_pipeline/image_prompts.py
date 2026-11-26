"""Image prompts: two photorealistic prompts per plan (2:3 for the guide card, 3:2 for the web cover)."""
from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from .config import FONTS_DIR, TEMPLATES_DIR, Config, ConfigError
from .guide import Report
from .text import count_words

FIELDS = (("template_prompt", "template_ratio"), ("cover_prompt", "cover_ratio"))


def validate(data: dict, cfg: Config) -> Report:
    rules = cfg["image_prompts"]
    report = Report()
    plans = data.get("plans") or []
    numbers = [p.get("n") for p in plans]
    if numbers != list(range(1, len(plans) + 1)):
        report.errors.append("Plan numbers must run 1..N in guide order (see `plans guide --order`).")
    for plan in plans:
        n = plan.get("n")
        for field, ratio_key in FIELDS:
            text = plan.get(field, "")
            if not text:
                report.errors.append(f"Plan {n}: missing {field}.")
                continue
            if rules[ratio_key] not in text:
                report.errors.append(f"Plan {n}: {field} must state the aspect ratio {rules[ratio_key]}.")
            lowered = text.lower()
            for clause in rules["required_clauses"]:
                if clause not in lowered:
                    report.errors.append(f"Plan {n}: {field} must include '{clause}'.")
            if count_words(text) > rules["max_words"]:
                report.warnings.append(f"Plan {n}: {field} has {count_words(text)} words (max {rules['max_words']}).")
    return report


def render(data_path: Path, cfg: Config, out: Path | None = None) -> tuple[Path, Report]:
    from weasyprint import HTML

    data = json.loads(Path(data_path).read_text(encoding="utf-8"))
    report = validate(data, cfg)
    if not report.ok:
        raise ConfigError("; ".join(report.errors))
    code, city = cfg.city(data["city"])
    month = data["month"].lower()
    ctx = {"fonts": FONTS_DIR.as_uri(), "code": code, "display_name": city["display_name"],
           "accent": city["palette"]["accent"], "brand": cfg["brand"], "rules": cfg["image_prompts"],
           "month": month, "year": data["year"], "plans": data["plans"]}
    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR), autoescape=True)
    out = Path(out) if out else Path(data_path).with_name(f"prompts-ilustraciones-{code.lower()}-{month}-{data['year']}.pdf")
    HTML(string=env.get_template("image_prompts.html").render(**ctx), base_url=str(TEMPLATES_DIR)).write_pdf(out)
    return out, report
