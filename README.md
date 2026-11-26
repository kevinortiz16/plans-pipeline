# plans-pipeline

[![CI](https://github.com/kevinortiz16/plans-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/kevinortiz16/plans-pipeline/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A small production pipeline that turns a month of curated city events into everything a content team needs to publish them:

- a **phone-sized PDF guide** with a linked index, category colors and Maps / info buttons on every plan,
- **weekly short-video scripts** (teleprompter PDF) plus matching **text-to-video prompts**,
- **photorealistic image prompts** in the two exact sizes the guide and the website need,
- the **SQL that publishes one city-week** on the website for exactly seven days.

I built it to run the monthly "planes" (things to do) content of a Spanish-language travel media brand covering Washington D.C., New York and Miami. The output is in Spanish because the audience is; the code, config and docs are in English.

![Sample guide: cover, linked index, plan cards and closing page](docs/img/guide.png)

## The problem

Every month the team picks about 24 events per city, then has to: lay them out in a guide people read on their phones, record five short videos a week, generate a photo for every plan in two aspect ratios, and publish each week's plans on the website only while that week's video is live. Done by hand that meant three cities × dozens of manual steps, and the same mistakes kept happening: a 15-second clip for a 12-second narration, images numbered in a different order than the guide, plans left online after their week.

This project encodes those rules once, validates the data before anything is rendered, and generates every artifact from a single JSON file per city.

## How it fits together

```mermaid
flowchart LR
    R[Research<br/>10 plans per week] --> S{Team picks<br/>24 per city}
    S --> P[plans image-prompts<br/>2:3 card + 3:2 cover]
    P --> IMG[(img/N.png<br/>img/cover/N.png)]
    S --> G[plans guide<br/>phone PDF]
    IMG --> G
    S --> V[plans scripts<br/>teleprompter + video prompts]
    V --> W[publish-sql<br/>one city-week, 7 days]
```

Each step is also wrapped as an AI-agent "skill" (natural-language instructions an assistant follows), so the whole month can be driven conversationally. See [docs/agent-workflow.md](docs/agent-workflow.md).

![Teleprompter, video prompts and image prompts](docs/img/scripts-and-prompts.png)

## Quick start

```bash
# WeasyPrint needs Pango: `brew install pango` on macOS, libpango on Linux
pip install -e ".[dev]"

plans guide examples/guide-dmv-diciembre.json --order            # which photo number goes with which plan
plans guide examples/guide-dmv-diciembre.json --images path/to/img # render the guide
plans scripts examples/scripts-dmv-diciembre.json                  # teleprompter + video prompts
plans image-prompts examples/image-prompts-dmv-diciembre.json      # image prompt sheet
plans publish-sql --city dc --week 2026-12-07                      # SQL to publish one week

pytest                                                             # 40 tests
```

Every render command has a `--check` flag that validates without rendering and exits non-zero on errors, so it can run in CI or a pre-commit hook.

## Rules the validators enforce

| Area | Rule | Why |
|---|---|---|
| Guide | Plans sort by date, ties by category priority; that order numbers the images | Photos are generated before the guide exists, so the numbering must be deterministic |
| Guide | Title ≤ 44 chars, description ≤ 80 (warnings) | Measured limits of the 112 × 162 pt card on a phone |
| Guide | Index pages never end on a lone category header | Readability on small screens |
| Scripts | Exactly 5 plans per week, each 10–12 s of narration at 2.7 words/s | Pace of a spoken Spanish reel |
| Scripts | The video prompt's length matches the narration within ±1 s | The clip is cut under the voice-over |
| Scripts | Only the last plan opens with the sign-off phrase | Format the audience recognizes |
| Image prompts | Each prompt states its ratio (2:3 or 3:2) and forbids text and logos | Image models drift to square and add fake signage |
| Publishing | Week = Monday–Sunday; visible exactly 7 days from publish, in New York time | A plan published Sunday stays until next Sunday, not until midnight UTC |
| Publishing | SQL touches one city, only hidden rows of that week, never deletes | Safe to review and run by hand |

## Design decisions

- **HTML + CSS → PDF with WeasyPrint.** The guide is a designed document (absolute positioning, custom fonts, internal links), and CSS paged media gives precise control with templates a designer can read. Pages are 360 × 640 pt so 1 pt ≈ 1 px on a phone.
- **Artwork generated as SVG in code.** Ornaments, icons and the background pattern take their colors from the month's theme, so a new month is a few lines of YAML, not new assets.
- **Configuration over code.** Brand, cities, palettes, monthly themes and every numeric rule live in [`config.yaml`](src/plans_pipeline/data/config.yaml). Pass `--config my.yaml` to override only what you need; it is deep-merged with the defaults.
- **Validation is separate from rendering.** `validate()` functions are pure and return errors and warnings; rendering refuses to run on errors. That keeps the tests fast (no PDF needed) and gives useful messages to non-technical users.
- **No credentials in the tool.** Publishing produces SQL for a human to review and run with their own session. The pipeline never connects to the database.
- **Placeholders instead of failures.** A missing photo renders as a numbered tile in the category color, so a draft guide can be shared before every image exists.

## Project layout

```
src/plans_pipeline/
  cli.py            `plans` command (guide, scripts, image-prompts, publish-sql)
  config.py         defaults + user YAML, city aliases, monthly themes
  guide.py          validation, ordering, index pagination, rendering
  scripts.py        narration timing rules, teleprompter and video prompt PDFs
  image_prompts.py  image prompt rules and PDF
  publishing.py     weekly window and publish SQL
  svg.py            themed ornaments and icons
  images.py         photo lookup, center crop, placeholders
  templates/        Jinja2 HTML templates
  fonts/            Poppins, Lora, Inter, Atkinson Hyperlegible (SIL OFL 1.1)
examples/           fictional sample data for every command
tests/              unit tests for every rule + end-to-end render tests
```

## Adding a month

Add a theme under `themes:` in your config (background, accent, category colors and the closing farewell). Cities and categories are config too, so the pipeline works for any city list.

## License

Code: MIT. Fonts: SIL Open Font License 1.1 (see `src/plans_pipeline/fonts/OFL.txt`). All sample data is fictional.
