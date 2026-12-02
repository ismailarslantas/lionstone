# Roadmap

Lionstone Pro & Studio follows one strategy: **a trustworthy edit + QA engine first, then the creative, pro and team workflows built on it.**

## ✅ v1.0.2 — Long recordings, FFmpeg 9, measured openings (latest)
- Constant-memory render on FFmpeg 6.1 and older; silent and very short clips render; Line Reveal and Logo Reveal on FFmpeg 9
- Reels QA measures the first three seconds; MCP errors carry their reason; optional `LIONSTONE_MCP_ROOT`

## ✅ v1.0.1 — A/V sync fix, fuzzing, pinned CI

## ✅ v1.0.0 — Motion FX Pack and Lionstone Editing
- 25 Motion FX with a person matte, Theatre.js keyframes, optional Synfig backend, brief-to-checked-video production loop, signed releases

## ✅ v0.4.2 — Lionstone Reels in English
- Command help, reports, editing room and the full guide in English; Reel Handbook updated; optional brand setup service documented

## ✅ v0.4.1 — Reels brand onboarding
- Brand identity from a talking-head take and 3-5 example Reels, numbered visual catalogue, "decide for me", memory with same-or-new identity

## ✅ v0.4.0 — Lionstone Reels
- Brand-specific Reels workflow: brand profiles, hook library, script lint, one-command delivery with SFX/music, covers, script-vs-video QA, editing room, content calendar

## ✅ v0.3.1 — A/V sync fix
- Audio and video stay in sync when a recording's audio ends before its video

## ✅ v0.3.0 — Lionstone Pro & Studio, free and open source
- Speech-aware editing: word-timestamp ASR (faster-whisper) or your own transcript; silence / filler / repeat / false-start cutting with three intensities, never inside a word
- Explainable `plan.json`, restore cuts, edit-by-transcript (delete / reorder / restore)
- Two-pass loudness, de-noise, click-free joins; exposure, looks and LUTs
- SRT / VTT / ASS captions, RTL + Turkish casing, captions avoid lower thirds
- 12 title effects (F01-F06, P01-P06) with Remotion and FFmpeg renderers
- Creative Suite: 133 looks, effects, transitions, motion and text presets with previews, keyframes and an agent
- Multicam, style learning, Shorts/Reels generator, FCPXML/EDL export
- Technical + editorial QA with auto-fix loop and vision QA; honest `skipped` reporting
- Team tools: roles, brand kits, versioned and locked presets, batch apply
- Lionstone Styles, MCP server, plugin API, `doctor`
- No license keys, no activation, no watermark: every feature is free (Apache-2.0)

## 🔜 Next
- [ ] Publish to PyPI and the MCP Registry; `doctor --json`; Docker image with a pinned FFmpeg
- [ ] First tests on real camera footage; "no speech found" warning; video-only input
- [ ] Delivery record (source, plan and output hashes, tool versions, QA verdict) and a whole-plan contact sheet before render
- [ ] Built-in speaker diarization (pyannote / NeMo, optional)
- [ ] Segment-level re-render: change a title → re-encode only affected GOPs
- [ ] Browser review UI: player + transcript + timeline + cut reasons + before/after (first step shipped: `lionstone reels room`)
- [ ] Reels: OCR-based text overflow check, cover A/B tracking from Instagram insights
- [ ] Breath detection and optional breath attenuation
- [ ] Filler lexicons: German, Spanish, French, Arabic, Portuguese (PRs welcome!)
- [ ] Personal edit memory: learn from accepted / restored cuts, inspectable & resettable
- [ ] Client approval links, shot-matching color across cameras
- [ ] Premiere XML (xmeml) and OpenTimelineIO export
- [ ] Evaluation set + KPI dashboard (cut error rate, QA catch rate, human-fix count)

Targets for every KPI are set on a real evaluation set, not guessed. Scope follows user tests and cost measurements.
