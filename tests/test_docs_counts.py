"""Numbers in the docs come from the catalogue. When a preset is added, this says where
the docs still hold the old count."""

import re
from pathlib import Path

import lionstone
from lionstone.pro.features.catalog import Catalog

ROOT = Path(__file__).resolve().parents[1]
PRESETS = list(Catalog().presets.values())
TOTAL = len(PRESETS)
READY = sum(p.implementationStatus == "ready" for p in PRESETS)


def _numbers(path: str, pattern: str) -> list[int]:
    return [int(n) for n in re.findall(pattern, (ROOT / path).read_text(encoding="utf-8"))]


def test_readme_preset_counts():
    ready = _numbers("README.md", r"(\d+) (?:original )?presets ready to render")
    ready += _numbers("README.md", r"(\d+) ready-to-render looks")
    total = _numbers("README.md", r"\((\d+) in the catalogue")
    assert ready and set(ready) == {READY}, f"README says {ready} ready, catalogue has {READY}"
    assert total and set(total) == {TOTAL}, f"README says {total} presets, catalogue has {TOTAL}"


def test_guides_preset_counts():
    assert set(_numbers("docs/PRO.md", r"Browse (\d+) presets")) == {TOTAL}
    guide = (ROOT / "docs/guides/creative-features.md").read_text(encoding="utf-8")
    m = re.search(r"(\d+) presets in the catalog, (\d+) ready", guide)
    assert m and (int(m.group(1)), int(m.group(2))) == (TOTAL, READY)


def test_version_is_the_same_everywhere():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{lionstone.__version__}"' in pyproject
    assert f"## {lionstone.__version__} " in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert (ROOT / "docs" / "releases" / f"v{lionstone.__version__}.md").exists()


def test_mcp_registry_entry_matches_the_package():
    """server.json is what the MCP Registry lists; PyPI proves ownership through the README."""
    import json
    server = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
    pkg = server["packages"][0]
    assert server["version"] == pkg["version"] == lionstone.__version__
    assert pkg["registryType"] == "pypi" and pkg["identifier"] == "lionstone"
    assert pkg["transport"]["type"] == "stdio"
    assert len(server["description"]) <= 100  # registry limit
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"mcp-name: {server['name']}" in readme
    workflow = (ROOT / ".github/workflows/publish.yml").read_text(encoding="utf-8")
    assert "skip-existing: true" in workflow and "sha256sum -c" in workflow
