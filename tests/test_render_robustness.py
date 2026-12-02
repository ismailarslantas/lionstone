"""Renders that used to die: long sources on FFmpeg 6.1, silent audio, very short clips,
unreadable files, and option typos that were accepted without a word."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from lionstone.cli import main
from lionstone.effects import Catalog
from lionstone.ingest import probe
from lionstone.models import EditPlan
from lionstone.plugins import registry
from lionstone.render import RenderOptions, build_graph, measurable

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")


def _ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def _clip(path: Path, *, size="640x360", dur=12.0, audio="sine=f=220:r=48000") -> Path:
    gate = "volume='if(between(mod(t,4),2.6,4),0,0.5)':eval=frame"
    _ff("-f", "lavfi", "-i", f"testsrc2=s={size}:r=30:d={dur}",
        "-f", "lavfi", "-i", f"{audio}:d={dur},{gate}" if audio.startswith("sine") else audio,
        "-t", str(dur), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", str(path))
    return path


# ---- memory ---------------------------------------------------------------------------

def test_graph_reads_each_input_pad_once(tmp_path: Path):
    """One pad label reused by N trims makes FFmpeg <= 6.1 hold every decoded frame
    (about 5 GB per minute of 1080p30). Every pad must be fanned out with split/asplit."""
    src = _clip(tmp_path / "talk.mp4")
    out = tmp_path / "out"
    assert main(["plan", str(src), "-o", str(out), "--no-asr"]) == 0
    plan = EditPlan.load(out / "plan.json")
    assert len(plan.segments) >= 3
    wd = tmp_path / "wd"
    wd.mkdir()
    graph, meta = build_graph(plan, probe(src), RenderOptions(captions="none"), wd,
                              catalog=Catalog(registry().effect_dirs), loudnorm="anull")
    n = meta["segments"]
    assert len(re.findall(r"\[0:v\]", graph)) == 1
    assert len(re.findall(r"\[0:a\]", graph)) == 1
    assert f"[0:v]split={n}" in graph and f"[0:a]asplit={n}" in graph


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="reads /proc for peak memory")
def test_render_memory_stays_flat(tmp_path: Path):
    """720p, 40 s, about ten segments: the old graph peaked near 1.5 GB here on FFmpeg 6.1."""
    import threading
    import time

    src = _clip(tmp_path / "talk.mp4", size="1280x720", dur=40.0)
    peak = {"kb": 0}
    stop = threading.Event()

    def watch():
        while not stop.is_set():
            for status in Path("/proc").glob("[0-9]*/status"):
                try:
                    text = status.read_text()
                except OSError:
                    continue
                if "\nName:\tffmpeg" in "\n" + text:
                    m = re.search(r"VmRSS:\s+(\d+) kB", text)
                    if m:
                        peak["kb"] = max(peak["kb"], int(m.group(1)))
            time.sleep(0.05)

    t = threading.Thread(target=watch, daemon=True)
    t.start()
    try:
        assert main(["edit", str(src), "-o", str(tmp_path / "out"), "--no-asr", "--fast",
                     "--captions", "none"]) == 0
    finally:
        stop.set()
        t.join()
    assert 0 < peak["kb"] < 700 * 1024, f"ffmpeg peaked at {peak['kb'] // 1024} MB"


# ---- loudness -------------------------------------------------------------------------

def test_measurable():
    ok = {"input_i": "-22.3", "input_tp": "-13.8", "input_lra": "0.6",
          "input_thresh": "-32.3", "target_offset": "0.04"}
    assert measurable(ok)
    assert not measurable(None)
    assert not measurable({**ok, "input_i": "-inf"})
    assert not measurable({**ok, "input_tp": "inf"})
    assert not measurable({k: v for k, v in ok.items() if k != "input_lra"})


def test_silent_audio_track_renders(tmp_path: Path):
    """A muted mic gives digital silence; loudnorm wrote NaN and the AAC encoder refused it."""
    src = _clip(tmp_path / "muted.mp4", dur=6.0, audio="anullsrc=r=48000:cl=stereo")
    out = tmp_path / "out"
    assert main(["edit", str(src), "-o", str(out), "--no-asr", "--fast"]) == 0
    assert (out / "muted.edit.mp4").stat().st_size > 0


def test_clip_shorter_than_a_loudness_block_renders(tmp_path: Path):
    """0.3 s is under one 400 ms loudness block: the measurement is -inf, which the
    re-normalise step passed straight to loudnorm (`measured_I=-inf` is out of range)."""
    src = tmp_path / "blip.mp4"
    _ff("-f", "lavfi", "-i", "testsrc2=s=320x180:r=30:d=0.3", "-f", "lavfi", "-i",
        "sine=f=300:r=48000:d=0.3", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", str(src))
    out = tmp_path / "out"
    assert main(["edit", str(src), "-o", str(out), "--no-asr", "--fast"]) == 0
    assert (out / "blip.edit.mp4").exists()


# ---- input and option errors ----------------------------------------------------------

def test_unreadable_files_say_why(tmp_path: Path, capsys):
    empty = tmp_path / "empty.mp4"
    empty.write_bytes(b"")
    junk = tmp_path / "junk.mp4"
    junk.write_bytes(bytes(range(256)) * 20)
    for path, words in ((empty, "empty"), (junk, "can't be read"),
                        (tmp_path / "nope.mp4", "file not found")):
        assert main(["edit", str(path), "-o", str(tmp_path / "o"), "--no-asr"]) == 1
        err = capsys.readouterr().err
        assert words in err and "command failed" not in err, err


def test_unknown_color_is_refused(tmp_path: Path):
    with pytest.raises(SystemExit) as e:
        main(["edit", str(tmp_path / "x.mp4"), "--color", "nope"])
    assert e.value.code == 2
