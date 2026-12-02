import asyncio
import shutil
import subprocess
import sys

import pytest

pytest.importorskip("mcp")

from lionstone.mcp_server import build, check_path  # noqa: E402


def test_mcp_server_builds():
    assert build() is not None


def test_check_path_is_off_by_default(monkeypatch, tmp_path):
    monkeypatch.delenv("LIONSTONE_MCP_ROOT", raising=False)
    check_path("path", "/etc/hosts")


def test_check_path_keeps_tools_inside_the_root(monkeypatch, tmp_path):
    monkeypatch.setenv("LIONSTONE_MCP_ROOT", str(tmp_path))
    check_path("path", str(tmp_path / "a" / "talk.mp4"))
    check_path("out_dir", "relative/out")
    for outside in ("/etc/hosts", str(tmp_path / ".." / "x.mp4"), str(tmp_path) + "-other/x.mp4"):
        with pytest.raises(PermissionError):
            check_path("path", outside)


async def _session(env, calls):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    params = StdioServerParameters(command=sys.executable, args=["-m", "lionstone", "mcp"],
                                   env=env)
    out = []
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            for name, args in calls:
                res = await s.call_tool(name, args)
                failed = getattr(res, "is_error", None)
                failed = getattr(res, "isError", False) if failed is None else failed
                out.append((bool(failed), res.content[0].text if res.content else ""))
    return out


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_tool_errors_tell_the_model_what_went_wrong(tmp_path):
    """Over stdio, as a client sees it: a wrong path or option must come back with its
    reason, not as a bare "Error executing tool"."""
    import os
    clip = tmp_path / "talk.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "testsrc2=s=320x180:r=25:d=2", "-f", "lavfi", "-i", "sine=f=220:d=2",
                    "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    str(clip)], check=True)
    env = {**os.environ, "LIONSTONE_MCP_ROOT": str(tmp_path)}
    ok, missing, bad_option, outside = asyncio.run(_session(env, [
        ("inspect_media", {"path": str(clip)}),
        ("inspect_media", {"path": str(tmp_path / "nope.mp4")}),
        ("plan_edit", {"path": str(clip), "out_dir": str(tmp_path / "o"),
                       "intensity": "extreme", "no_asr": True}),
        ("inspect_media", {"path": "/etc/hosts"}),
    ]))
    assert ok[0] is False and '"duration"' in ok[1]
    assert missing[0] and "file not found" in missing[1]
    assert bad_option[0] and "balanced" in bad_option[1]
    assert outside[0] and "outside the allowed folder" in outside[1]
