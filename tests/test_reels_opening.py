"""Reels opening check: what the first three seconds hold, measured from the plan."""

from lionstone.models import EditPlan, GraphicEvent, QAReport, Segment, Word
from lionstone.reels.checks import opening, reels_qa


def _plan(words, *, graphics=(), segments=((0.0, 10.0),), reels=None) -> EditPlan:
    return EditPlan(
        source="talk.mp4", duration=10.0, intensity="balanced",
        segments=[Segment(f"s{i}", a, b) for i, (a, b) in enumerate(segments)],
        words=[Word(f"w{i}", a, b) for i, (a, b) in enumerate(words)],
        graphics=list(graphics), meta={"reels": reels or {}})


def _words(start, n, step=0.35, length=0.3):
    return [(start + i * step, start + i * step + length) for i in range(n)]


HOOK = GraphicEvent("g0", "F01", 0.0, 2.5, "Stop scrolling")


def test_a_tight_opening_passes():
    o = opening(_plan(_words(0.1, 12), graphics=[HOOK]))
    assert o["notes"] == []
    assert o["first_word_at"] == 0.1 and o["words"] >= 8 and o["text_on_screen"]


def test_late_first_word_and_dead_air_are_measured():
    o = opening(_plan([(1.4, 1.7), (1.8, 2.1)], graphics=[HOOK]))
    notes = " | ".join(o["notes"])
    assert "first word lands at 1.40s" in notes
    assert "2 word(s)" in notes
    assert "1.40s without speech" in notes


def test_silence_and_missing_text_are_reported():
    o = opening(_plan(_words(5.0, 6)))
    assert o["first_word_at"] is None
    assert any("nobody speaks" in n for n in o["notes"])
    assert any("sound-off" in n for n in o["notes"])


def test_times_follow_the_cut_not_the_source():
    """The first 2 s of the source are cut, so a word at 2.1 s opens the Reel at 0.1 s."""
    o = opening(_plan(_words(2.1, 12), graphics=[HOOK], segments=((2.0, 10.0),)))
    assert o["first_word_at"] == 0.1 and o["notes"] == []


def test_a_brand_can_move_the_limits():
    plan = _plan(_words(0.9, 10), graphics=[HOOK])
    assert any("first word" in n for n in opening(plan)["notes"])
    assert not any("first word" in n for n in opening(plan, {"first_word_by": 1.0})["notes"])


def test_qa_reports_it_without_blocking_and_skips_honestly():
    r = QAReport("reel.mp4")
    reels_qa(r, {"plan": _plan([(1.4, 1.7)], graphics=[HOOK])})
    check = {c.name: c for c in r.checks}["reels_opening"]
    assert check.status == "warning" and r.deliverable
    assert {i.severity for i in r.issues if i.check == "reels_opening"} == {"low"}

    r = QAReport("reel.mp4")
    reels_qa(r, {"plan": _plan([], graphics=[HOOK])})
    assert {c.name: c for c in r.checks}["reels_opening"].status == "skipped"
