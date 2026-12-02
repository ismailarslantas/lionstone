# Publishing to PyPI and the MCP Registry

A tag builds and signs the GitHub release (`release` workflow). The `publish` workflow then uploads **the same
files** to PyPI and lists the server in the MCP Registry. Nothing is rebuilt, and no token is stored: both use
GitHub's short-lived identity (OIDC).

Both steps are off until you switch them on, so a release can never fail because of a registry.

## One-time setup

### 1. PyPI (about five minutes, done by the project owner)

1. Create an account on [pypi.org](https://pypi.org/account/register/) and turn on two-factor authentication.
2. Open [Publishing](https://pypi.org/manage/account/publishing/) and add a **pending publisher** for GitHub:

   | Field | Value |
   |---|---|
   | PyPI project name | `lionstone` |
   | Owner | `ismailarslantas` |
   | Repository name | `lionstone` |
   | Workflow name | `publish.yml` |
   | Environment name | leave empty |

3. In the GitHub repository: Settings → Secrets and variables → Actions → **Variables** → New repository
   variable `PYPI_PUBLISH` = `true`.

The project name is reserved for you when the first upload succeeds. If PyPI says the name is taken or too
similar to another project, stop there and pick the name before anything else is changed.

### 2. First upload

Actions → **publish** → Run workflow → tag `v1.0.2` (or wait for the next tag: it runs by itself after `release`).
Check [pypi.org/project/lionstone](https://pypi.org/project/lionstone/), then:

```bash
pip install "lionstone[all]"
lionstone doctor
```

### 3. MCP Registry

The registry checks that the package on PyPI names the server: the README carries
`mcp-name: io.github.ismailarslantas/lionstone`. v1.0.2 was built before that line existed, so the **first
version that can be listed is the next release**.

After that release is on PyPI, add the repository variable `MCP_REGISTRY_PUBLISH` = `true` and run **publish**
for its tag once. From then on every release is listed automatically. No account is needed: the registry
accepts the `io.github.ismailarslantas/*` name from this repository's own identity.

## What users get

```bash
uvx --from "lionstone[mcp]" lionstone mcp      # what an MCP client runs from the registry entry
```

`server.json` describes that command. The `publish` workflow writes the released version into it; the copy in
the repository is kept equal to the package version by `tests/test_docs_counts.py`.

## Every release after setup

Nothing extra: tag, and `release` then `publish` do the rest. To repeat a publish, run **publish** by hand with
the tag; files already on PyPI are skipped.

## Known limits

- Pictures in the README use paths inside the repository, so they do not show on the PyPI project page. The
  text and commands do.
- The MCP Registry is in preview and its `server.json` format can change. `mcp-publisher` is pinned by version
  and checksum in `publish.yml`; update both together.
