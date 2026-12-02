# MCP server

```bash
pip install "lionstone[mcp,whisper] @ git+https://github.com/ismailarslantas/lionstone"
lionstone mcp   # stdio
```

**Claude Desktop** (`claude_desktop_config.json`) · **Claude Code** (`claude mcp add lionstone -- lionstone mcp`) · **Cursor** (`.cursor/mcp.json`):

```json
{ "mcpServers": { "lionstone": { "command": "lionstone", "args": ["mcp"] } } }
```

| Tool | Purpose |
|---|---|
| `inspect_media(path)` | metadata + validation warnings |
| `plan_edit(path, intensity, profile, title, speakers, chapters, language, no_asr)` | analyze → plan summary with every cut and reason |
| `get_transcript(plan_path)` | editable transcript |
| `edit_transcript(plan_path, transcript_markdown)` | cut / reorder by text |
| `restore_cuts(plan_path, cut_ids, restore)` | undo / redo cuts |
| `render_plan(plan_path, captions, aspect)` | render + QA → `deliverable` + QA markdown |
| `list_effects(category, style, tier)` | effect catalog with lock state |
| `editing_init(folder, footage, brief)` | [Lionstone Editing](editing.md): write or update `brief.json` |
| `editing_run(folder, from_stage)` | run the production loop → stage states, next stage, `deliverable` |
| `editing_status(folder)` | read `production.json` |

Example prompt: *"Plan an edit of ~/Videos/ep12.mp4 in Turkish, natural intensity. Show me cuts under 0.7 confidence, restore the ones that remove meaning, then render for YouTube and summarise the QA."*

## Errors the assistant can act on

A wrong path, a damaged file or an unknown option comes back with its reason (`inspect_media: file not found: …`,
`plan_edit: intensity must be one of balanced, dynamic, natural`), so the assistant can correct the call instead of
guessing.

## Keeping the server inside one folder

On your own computer the server reads and writes wherever you point it. On a shared machine or a hosted worker, set
`LIONSTONE_MCP_ROOT` and every path a tool receives (`path`, `out_dir`, `plan_path`, `folder`, `footage`) must be
inside that folder; anything else is refused before FFmpeg runs.

```json
{"mcpServers": {"lionstone": {"command": "lionstone", "args": ["mcp"],
                              "env": {"LIONSTONE_MCP_ROOT": "/srv/lionstone/projects"}}}}
```
