from plans_pipeline import guide


def test_example_guide_is_valid(guide_data, cfg):
    report = guide.validate(guide_data, cfg)
    assert report.ok, report.errors


def test_plans_sort_by_date_then_category_priority(guide_data, cfg):
    ordered = guide.order_plans(guide_data["plans"], cfg)
    dates = [p["date"] for p in ordered]
    assert dates == sorted(dates)
    same_day = [p["category"] for p in ordered if p["date"] == "2026-12-05"]
    assert same_day == ["eventos", "conciertos"]   # eventos has higher priority than conciertos


def test_image_order_table_numbers_follow_guide_order(guide_data, cfg):
    table = guide.image_order_table(guide_data["plans"], cfg).splitlines()
    assert table[2].startswith("| 1 | MAR 1 | 1 |")
    assert len(table) == 2 + len(guide_data["plans"])


def test_unknown_category_and_bad_date_are_errors(guide_data, cfg):
    guide_data["plans"][0]["category"] = "deportes"
    guide_data["plans"][1]["date"] = "12/02/2026"
    report = guide.validate(guide_data, cfg)
    assert any("deportes" in e for e in report.errors)
    assert any("YYYY-MM-DD" in e for e in report.errors)


def test_long_title_is_only_a_warning(guide_data, cfg):
    guide_data["plans"][0]["title"] = "x" * 60
    report = guide.validate(guide_data, cfg)
    assert report.ok
    assert any("title has 60 characters" in w for w in report.warnings)


def test_missing_fields_are_reported(guide_data, cfg):
    del guide_data["plans"][0]["link"]
    report = guide.validate(guide_data, cfg)
    assert any("missing link" in e for e in report.errors)


def _categories(sizes):
    return [{"key": f"c{i}", "plans": [{}] * n} for i, n in enumerate(sizes)]


def test_index_fits_small_month_on_one_page():
    assert len(guide.paginate_index(_categories([2, 2]))) == 1


def test_index_never_leaves_a_header_alone_at_the_bottom():
    pages = guide.paginate_index(_categories([3, 3, 3, 3, 3, 3]))
    for page in pages:
        assert page[-1]["kind"] == "row"
    assert sum(1 for p in pages for b in p if b["kind"] == "row") == 18


def test_short_venue_keeps_name_and_state():
    assert guide.short_venue("Muelle del Río, 100 Water St, Ciudad, DC") == "Muelle del Río, DC"
    assert guide.short_venue("Online") == "Online"
