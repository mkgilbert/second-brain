from collections import Counter
from datetime import date
from pathlib import Path

from migrate import day_path, find_org_tags, merge, parse_daily_md, parse_md, parse_org

TAGS = {"cache": "cache", "int": "interrupt", "pe": "pe"}


def test_org_day_headline_and_tag():
    e = parse_org("* January\n** Mon 1/6\n*** <cache> Fixed it\n", 2025, TAGS)
    assert e[date(2025, 1, 6)] == ["- #cache Fixed it"]


def test_org_multiple_leading_tags():
    e = parse_org("* January\n** Mon 1/6\n*** <cache> <int> x\n", 2025, TAGS)
    assert e[date(2025, 1, 6)] == ["- #cache #interrupt x"]


def test_org_body_angle_text_not_tagged():
    e = parse_org("* March\n** Tue 3/4\n*** <int> look at <type> param\n", 2025, TAGS)
    assert e[date(2025, 3, 4)] == ["- #interrupt look at <type> param"]


def test_org_unknown_leading_tag_left_verbatim():
    e = parse_org("* March\n** Tue 3/4\n*** <zzz> thing\n", 2025, TAGS)
    assert e[date(2025, 3, 4)] == ["- <zzz> thing"]


def test_org_done_closed_becomes_task():
    src = "* January\n** Fri 1/10\n*** DONE post results\nCLOSED: [2025-01-13 Mon 10:05]\n"
    assert parse_org(src, 2025, TAGS)[date(2025, 1, 10)] == ["- [x] post results ✅ 2025-01-13"]


def test_org_canceled_task():
    src = "* January\n** Fri 1/10\n*** CANCELED drop it\n"
    assert parse_org(src, 2025, {})[date(2025, 1, 10)] == ["- [-] drop it"]


def test_org_todo_and_checkboxes():
    src = "* June\n** Mon 6/27\n*** TODO setup [1/2]\n    * [X] zsh\n    * [ ] tmux\n"
    assert parse_org(src, 2022, {})[date(2022, 6, 27)] == [
        "- [ ] setup [1/2]", "\t- [x] zsh", "\t- [ ] tmux"]


def test_org_nested_list_keeps_relative_indent():
    src = "* June\n** Mon 6/27\n*** a\n    - b\n        - c\n"
    assert parse_org(src, 2022, {})[date(2022, 6, 27)] == ["- a", "\t- b", "\t\t- c"]


def test_org_body_text_is_continuation():
    src = "* June\n** Mon 6/27\n*** a\nmore text\n"
    assert parse_org(src, 2022, {})[date(2022, 6, 27)] == ["- a", "\tmore text"]


def test_org_deeper_headline_indents():
    src = "* May\n** Wed 5/7\n*** a\n**** b\n"
    assert parse_org(src, 2025, {})[date(2025, 5, 7)] == ["- a", "\t- b"]


def test_org_inline_markup():
    src = "* May\n** Wed 5/7\n*** see ~foo~ and =bar= at [[https://x.y][link]]\n"
    assert parse_org(src, 2025, {})[date(2025, 5, 7)] == ["- see `foo` and `bar` at [link](https://x.y)"]


def test_org_title_and_legend_ignored():
    src = "#+TITLE: Journal 2025\nProjects:\n<cache> = Storage\n\n* January\n** Mon 1/6\n*** x\n"
    assert list(parse_org(src, 2025, TAGS)) == [date(2025, 1, 6)]


def test_org_range_and_suffix_heading_kept():
    src = "* December\n** Mon 12/26 - Fri 12/30\n*** a\n** Fri 1/12 [on-call]\n*** b\n"
    e = parse_org(src, 2022, {})
    assert e[date(2022, 12, 26)] == ["# Mon 12/26 - Fri 12/30", "- a"]
    assert e[date(2022, 1, 12)] == ["# Fri 1/12 [on-call]", "- b"]


def test_org_two_letter_weekday():
    assert list(parse_org("* July\n** Fr 7/22\n*** a\n", 2022, {})) == [date(2022, 7, 22)]


def test_md_monthly_split():
    e = parse_md("# Thu 10/1\n- a\n# Fri 10/2\n- b\n", 2026, 10)
    assert e == {date(2026, 10, 1): ["- a"], date(2026, 10, 2): ["- b"]}


def test_md_level_two_day_heading():
    e = parse_md("# Mon 9/7\n- a\n## Tue 9/8\n- b\n", 2026, 9)
    assert e[date(2026, 9, 8)] == ["- b"]


def test_md_range_heading_goes_to_first_day():
    e = parse_md("# Mon 8/3 - Fri 8/7\n- vacation\n", 2026, 8)
    assert e == {date(2026, 8, 3): ["# Mon 8/3 - Fri 8/7", "- vacation"]}


def test_md_range_across_year_end_uses_file_year():
    e = parse_md("# Wed 12/17 - Wed 12/31\n- x\n", 2025, 12)
    assert list(e) == [date(2025, 12, 17)]


def test_md_trailing_blank_lines_trimmed():
    e = parse_md("# Thu 10/1\n- a\n\n\n# Fri 10/2\n- b\n", 2026, 10)
    assert e[date(2026, 10, 1)] == ["- a"]


def test_daily_md_whole_file():
    assert parse_daily_md("# Zoox Cache work\n- a\n", date(2025, 6, 23)) == {
        date(2025, 6, 23): ["# Zoox Cache work", "- a"]}


def test_merge_primary_wins_secondary_only_lines_added():
    d = date(2025, 6, 13)
    merged, days = merge({d: ["- a", "- b"]}, {d: ["- a", "- c"]})
    assert merged[d] == ["- a", "- b", "", "## From org journal", "- c"] and days == [d]


def test_merge_ignores_whitespace_differences():
    d = date(2025, 6, 13)
    merged, days = merge({d: ["- a  b"]}, {d: ["-  a b "]})
    assert merged[d] == ["- a  b"] and days == []


def test_merge_secondary_only_day_copied_unreported():
    d = date(2024, 1, 2)
    merged, days = merge({}, {d: ["- x"]})
    assert merged[d] == ["- x"] and days == []


def test_day_path():
    assert day_path(Path("j"), date(2026, 10, 20)) == Path("j/2026/10-October/2026-10-20.md")


def test_find_org_tags_only_leading():
    assert find_org_tags("*** <cache> <hack> a <type>\n") == Counter({"cache": 1, "hack": 1})


def test_find_org_tags_after_keyword():
    assert find_org_tags("*** DONE <pe> a\n") == Counter({"pe": 1})


def test_load_monthly_preamble_goes_to_first_day_frontmatter_dropped(tmp_path):
    from migrate import _load
    (tmp_path / "2026").mkdir()
    (tmp_path / "2026" / "July.md").write_text("NOTE: keep me\n# Wed 7/1\n- a\n")
    (tmp_path / "2026" / "June.md").write_text("---\ntags:\n---\n# Mon 6/1\n- b\n")
    entries, _ = _load(tmp_path, {})
    assert entries[date(2026, 7, 1)] == ["NOTE: keep me", "", "- a"]
    assert entries[date(2026, 6, 1)] == ["- b"]


def test_load_reports_repeated_day_heading(tmp_path):
    from migrate import _load
    (tmp_path / "2023.org").write_text("* March\n** Sat 3/4\n*** a\n** Sat 3/4\n*** b\n")
    entries, report = _load(tmp_path, {})
    assert entries[date(2023, 3, 4)] == ["- a", "- b"]
    assert any("2023-03-04" in line and "more than once" in line for line in report)


def test_load_applies_heading_fixes(tmp_path):
    from migrate import _load
    (tmp_path / "2023.org").write_text("* March\n** Sat 3/4\n*** a\n** Sun 3/4\n*** b\n")
    entries, report = _load(tmp_path, {}, {"2023.org": {"** Sun 3/4": "** Sun 3/5"}})
    assert entries[date(2023, 3, 4)] == ["- a"] and entries[date(2023, 3, 5)] == ["- b"]
    assert any("Sun 3/5" in line for line in report)
