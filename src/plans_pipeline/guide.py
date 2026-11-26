"""Monthly guide: a phone-sized PDF (360 x 640 pt) with cover, how-to, linked index and 3 plans per page."""
from __future__ import annotations

import datetime as dt
import json
import tempfile
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from . import svg
from .config import DAY_ABBR, FONTS_DIR, MONTHS, TEMPLATES_DIR, Config, ConfigError
from .images import crop_to, find_image, placeholder

REQUIRED_FIELDS = ("title", "category", "date", "description", "hours", "venue", "price", "link")
INDEX_FIRST_PAGE_CAPACITY = 470   # points available under the index title
INDEX_PAGE_CAPACITY = 540
INDEX_ROW_HEIGHT = 40


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def validate(data: dict, cfg: Config) -> Report:
    """Check the guide data before rendering. Errors block rendering; warnings do not."""
    report = Report()
    if data.get("month", "").lower() not in MONTHS:
        report.errors.append(f"Unknown month: {data.get('month')!r}.")
    plans = data.get("plans") or []
    if not plans:
        report.errors.append("The guide has no plans.")
    limits = cfg["guide"]
    for i, plan in enumerate(plans, start=1):
        missing = [f for f in REQUIRED_FIELDS if not plan.get(f)]
        if missing:
            report.errors.append(f"Plan {i}: missing {', '.join(missing)}.")
            continue
        if plan["category"] not in cfg.category_keys:
            report.errors.append(f"Plan {i}: unknown category {plan['category']!r}.")
        try:
            date = dt.date.fromisoformat(plan["date"])
            if data.get("month") in MONTHS and date.month != MONTHS.index(data["month"]) + 1:
                report.warnings.append(f"Plan {i} ({plan['title']}) is dated outside {data['month']}.")
        except ValueError:
            report.errors.append(f"Plan {i}: date {plan['date']!r} is not YYYY-MM-DD.")
        if len(plan["title"]) > limits["max_title_chars"]:
            report.warnings.append(f"Plan {i}: title has {len(plan['title'])} characters "
                                   f"(max {limits['max_title_chars']}) and may be cut.")
        if len(plan["description"]) > limits["max_description_chars"]:
            report.warnings.append(f"Plan {i}: description has {len(plan['description'])} characters "
                                   f"(max {limits['max_description_chars']}).")
    return report


def order_plans(plans: list[dict], cfg: Config) -> list[dict]:
    """Chronological order; same-day ties go by category priority. This order numbers the images."""
    priority = {key: i for i, key in enumerate(cfg.category_keys)}
    return sorted(plans, key=lambda p: (p["date"], priority[p["category"]]))


def image_order_table(plans: list[dict], cfg: Config) -> str:
    """Markdown table telling the team which photo number belongs to which plan."""
    per_page = cfg["guide"]["plans_per_page"]
    labels = cfg.category_labels
    rows = ["| Image | Date | Page | Category | Plan |", "|---|---|---|---|---|"]
    for n, plan in enumerate(order_plans(plans, cfg), start=1):
        d = dt.date.fromisoformat(plan["date"])
        rows.append(f"| {n} | {DAY_ABBR[d.weekday()]} {d.day} | {1 + (n - 1) // per_page} "
                    f"| {labels[plan['category']]} | {plan['title']} |")
    return "\n".join(rows)


def paginate_index(categories: list[dict]) -> list[list[dict]]:
    """Split the index into pages. A category header never sits alone at the bottom of a page."""
    blocks: list[dict] = []
    for cat in categories:
        blocks.append({"kind": "header", "category": cat, "height": INDEX_ROW_HEIGHT})
        blocks += [{"kind": "row", "plan": p, "height": INDEX_ROW_HEIGHT} for p in cat["plans"]]
    pages: list[list[dict]] = []
    current: list[dict] = []
    used, capacity = 0, INDEX_FIRST_PAGE_CAPACITY
    for block in blocks:
        keep_with_next = INDEX_ROW_HEIGHT if block["kind"] == "header" else 0
        if current and used + block["height"] + keep_with_next > capacity:
            pages.append(current)
            current, used, capacity = [], 0, INDEX_PAGE_CAPACITY
        current.append(block)
        used += block["height"]
    if current:
        pages.append(current)
    return pages


def short_venue(venue: str) -> str:
    """'Hall, 123 Main St, City, ST' -> 'Hall, ST' so it fits on one line."""
    parts = [p.strip() for p in venue.split(",")]
    return parts[0] if len(parts) == 1 else f"{parts[0]}, {parts[-1]}"


def maps_url(plan: dict) -> str:
    query = plan.get("maps_query") or plan["venue"]
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(query)


def render(data_path: Path, cfg: Config, images_dir: Path | None = None, out: Path | None = None) -> tuple[Path, Report]:
    from weasyprint import HTML  # imported lazily so validation works without system libraries

    data = json.loads(Path(data_path).read_text(encoding="utf-8"))
    report = validate(data, cfg)
    if not report.ok:
        raise ConfigError("; ".join(report.errors))

    code, city = cfg.city(data["city"])
    month = data["month"].lower()
    month_num = MONTHS.index(month) + 1
    year = int(data["year"])
    theme = cfg.theme(month)
    palette = city["palette"]
    labels = cfg.category_labels
    card_size = tuple(cfg["guide"]["card_image_px"])
    tmp = Path(tempfile.mkdtemp(prefix="plans_guide_"))

    plans = [dict(p) for p in order_plans(data["plans"], cfg)]
    missing_images = []
    for n, plan in enumerate(plans, start=1):
        color = theme["category_colors"][plan["category"]]
        d = dt.date.fromisoformat(plan["date"])
        source = find_image(images_dir, str(n))
        dest = tmp / f"card{n}.jpg"
        if source:
            crop_to(source, card_size, dest)
        else:
            missing_images.append(n)
            placeholder(str(n), card_size, color, dest)
        plan.update({
            "n": n, "image": dest.as_uri(), "color": color, "category_label": labels[plan["category"]],
            "day_num": f"{d.day:02d}", "day_abbr": DAY_ABBR[d.weekday()],
            "maps_url": maps_url(plan), "venue_short": short_venue(plan["venue"]),
            "icon_clock": svg.icon_small("clock", color), "icon_pin": svg.icon_small("pin", color),
            "icon_ticket": svg.icon_small("ticket", color), "icon_pin_button": svg.icon_button("pin", color),
        })
    if missing_images:
        report.warnings.append("Missing images (placeholders used): " + ", ".join(map(str, missing_images)))

    categories = []
    for key in cfg.category_keys:
        in_cat = [p for p in plans if p["category"] == key]
        if in_cat:
            categories.append({"key": key, "label": labels[key], "color": theme["category_colors"][key], "plans": in_cat})

    def write_svg(name: str, content: str) -> str:
        path = tmp / name
        path.write_text(content, encoding="utf-8")
        return path.as_uri()

    category_colors = [theme["category_colors"][k] for k in cfg.category_keys]
    next_month = MONTHS[month_num % 12]
    context = {
        "fonts": FONTS_DIR.as_uri(), "t": theme, "pc": palette, "city": city, "brand": cfg["brand"],
        "year": year, "month": month, "month_title": month.capitalize(), "next_month": next_month,
        "plans": plans, "categories": categories, "index_pages": paginate_index(categories),
        "per_page": cfg["guide"]["plans_per_page"],
        "intro": (f'{len(plans)} planes para vivir <b>{city["display_name"]}</b> este {month}: cultura, luces de '
                  f'temporada, conciertos y esos planes que pocos conocen. Ordenados por fecha y por categoría, '
                  f'con lugar, precio y enlaces directos.'),
        "closing_quote": data.get("closing_quote") or city["closing_quote"],
        "sample": bool(data.get("sample")),
        "bg_pattern": write_svg("pattern.svg", svg.snowflake_pattern(theme["light"], 0.09)),
        "header_garland": write_svg("garland.svg", svg.header_garland(category_colors, theme["metal"])),
        "cover_ornament": write_svg("cover.svg", svg.cover_ornament(palette["accent"], palette["ornament"])),
        "closing_ornament": write_svg("closing.svg", svg.closing_ornament(palette["accent"], palette["ornament"], palette["ornament2"])),
        "mark_light": write_svg("mark_light.svg", svg.brand_mark(palette["accent"], theme["light"])),
        "icon_info_white": svg.icon_button("info", "#FFFFFF"),
        "icon_pin_dark": svg.icon_button("pin", theme["dark"]),
    }
    env = Environment(loader=FileSystemLoader(TEMPLATES_DIR), autoescape=True)
    html = env.get_template("guide.html").render(**context)
    out = Path(out) if out else Path(data_path).with_name(f"planes-{month}-{year}-{code.lower()}.pdf")
    HTML(string=html, base_url=str(TEMPLATES_DIR)).write_pdf(out)
    return out, report
