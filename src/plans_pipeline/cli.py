"""Command line entry point: `plans <command> ...`."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from . import guide, image_prompts, publishing, scripts
from .config import ConfigError, load_config


def _print_report(report) -> None:
    for message in report.errors:
        print(f"error: {message}", file=sys.stderr)
    for message in report.warnings:
        print(f"warning: {message}", file=sys.stderr)


def _load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def cmd_guide(args, cfg) -> int:
    data = _load(args.data)
    report = guide.validate(data, cfg)
    if args.order:
        if report.ok:
            print(guide.image_order_table(data["plans"], cfg))
        _print_report(report)
        return 0 if report.ok else 1
    if args.check:
        _print_report(report)
        print("OK" if report.ok else f"{len(report.errors)} error(s)")
        return 0 if report.ok else 1
    out, report = guide.render(Path(args.data), cfg, Path(args.images) if args.images else None,
                               Path(args.out) if args.out else None)
    _print_report(report)
    print(f"PDF: {out}")
    return 0


def cmd_scripts(args, cfg) -> int:
    report = scripts.validate(_load(args.data), cfg)
    if args.check:
        _print_report(report)
        print("OK" if report.ok else f"{len(report.errors)} error(s)")
        return 0 if report.ok else 1
    outputs, report = scripts.render(Path(args.data), cfg, Path(args.out_dir) if args.out_dir else None)
    _print_report(report)
    for path in outputs:
        print(f"PDF: {path}")
    return 0


def cmd_image_prompts(args, cfg) -> int:
    report = image_prompts.validate(_load(args.data), cfg)
    if args.check:
        _print_report(report)
        print("OK" if report.ok else f"{len(report.errors)} error(s)")
        return 0 if report.ok else 1
    out, report = image_prompts.render(Path(args.data), cfg, Path(args.out) if args.out else None)
    _print_report(report)
    print(f"PDF: {out}")
    return 0


def cmd_publish_sql(args, cfg) -> int:
    _, city = cfg.city(args.city)
    week = dt.date.fromisoformat(args.week)
    now = dt.datetime.fromisoformat(args.now) if args.now else dt.datetime.now(dt.timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=dt.timezone.utc)
    print(publishing.publish_sql(city["slug"], week, now, cfg))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="plans", description="Monthly 'plans' content pipeline.")
    parser.add_argument("--config", help="YAML file that overrides the default configuration")
    sub = parser.add_subparsers(dest="command", required=True)

    g = sub.add_parser("guide", help="render the monthly phone guide (PDF)")
    g.add_argument("data")
    g.add_argument("--images", help="folder with 1.jpg, 2.png, ... in guide order")
    g.add_argument("--out")
    g.add_argument("--order", action="store_true", help="print which image number goes with each plan")
    g.add_argument("--check", action="store_true", help="validate only")
    g.set_defaults(func=cmd_guide)

    s = sub.add_parser("scripts", help="render the teleprompter and video prompt PDFs")
    s.add_argument("data")
    s.add_argument("--out-dir")
    s.add_argument("--check", action="store_true")
    s.set_defaults(func=cmd_scripts)

    i = sub.add_parser("image-prompts", help="render the image prompt PDF")
    i.add_argument("data")
    i.add_argument("--out")
    i.add_argument("--check", action="store_true")
    i.set_defaults(func=cmd_image_prompts)

    p = sub.add_parser("publish-sql", help="print the SQL that publishes one city-week")
    p.add_argument("--city", required=True)
    p.add_argument("--week", required=True, help="any date inside the week (YYYY-MM-DD)")
    p.add_argument("--now", help="override the current time (ISO 8601), for testing")
    p.set_defaults(func=cmd_publish_sql)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args, load_config(args.config))
    except ConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
