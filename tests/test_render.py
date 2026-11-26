"""End-to-end: render every example and check that real PDFs come out."""
import pytest

from plans_pipeline import guide, image_prompts, scripts
from plans_pipeline.cli import main

from .conftest import EXAMPLES

pytest.importorskip("weasyprint")
pytestmark = pytest.mark.render


def _is_pdf(path):
    return path.exists() and path.read_bytes()[:5] == b"%PDF-" and path.stat().st_size > 10_000


def test_guide_renders_with_placeholders(tmp_path, cfg):
    out, report = guide.render(EXAMPLES / "guide-dmv-diciembre.json", cfg, None, tmp_path / "g.pdf")
    assert _is_pdf(out)
    assert any("placeholders" in w for w in report.warnings)


def test_scripts_render_two_pdfs(tmp_path, cfg):
    outputs, _ = scripts.render(EXAMPLES / "scripts-dmv-diciembre.json", cfg, tmp_path)
    assert len(outputs) == 2 and all(_is_pdf(p) for p in outputs)


def test_image_prompts_render(tmp_path, cfg):
    out, _ = image_prompts.render(EXAMPLES / "image-prompts-dmv-diciembre.json", cfg, tmp_path / "i.pdf")
    assert _is_pdf(out)


def test_cli_check_returns_nonzero_on_invalid_data(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text('{"city": "DMV", "month": "diciembre", "year": 2026, "plans": []}', encoding="utf-8")
    assert main(["guide", str(bad), "--check"]) == 1
    assert "no plans" in capsys.readouterr().err
