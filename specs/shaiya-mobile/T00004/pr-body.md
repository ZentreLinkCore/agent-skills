Spec: `.agents/specs/shaiya-mobile/T00004/spec.md` (v1.3, Done)
Summary: `.agents/specs/shaiya-mobile/T00004/summary.md` (v2)

## What this adds

A reproducible pipeline that extracts Shaiya `.3DC` meshes, `.ANI` animations and `.dds` textures from the packed 3.14 GB client archive, converts them to Unity formats, and assembles mobile-ready character prefabs for the four playable races. Delivered through Addressables; no artwork enters the repository.

- `tools/asset-extractor/` — streams `data.sah`/`data.saf` read-only with path-traversal validation, `--filter <glob>`, SHA-256 archive revision tracking, byte-reproducible `manifest.json`
- `tools/asset-converter/` — batch conversion with per-file error isolation
- `Assets/Scripts/Formats/` — one `.3DC` / `.ANI` / texture parser each, shared by the Editor and the CLI
- `Assets/Editor/AssetPipeline/` — rig and clip import, mobile import post-processors (ASTC 6×6, non-readable meshes), prefab assembly, Addressables group bound to profile variables
- 46 non-meta files; version `0.4.0` → `0.5.0`

## Verification

| Check | Result |
| --- | --- |
| `verify.md` v5 (full run vs spec v1.3) | ✅ PASS — 26/26 AC met, 0 findings open, READY FOR MERGE |
| `code-review.md` v1.1 | APPROVED WITH COMMENTS — 0 CRITICAL/HIGH open |
| `investigation.md` | ✅ ROOT CAUSE CONFIRMED and fixed (row-major bind poses) |
| Unity EditMode | 137/137 |
| Unity PlayMode | 60/60 |
| .NET (`dotnet test`) | 20/20 |
| MT-02 (manual rig scrub in the Animation window) | Performed and confirmed by the ticket owner |

Real-archive run: 31,142/31,142 entries extracted (3.14 GB, 96.9 s), two full runs byte-identical (3,444,805-byte manifest), peak working set 79.6 MB against a 512 MB limit, both source archives' hashes unchanged.

## Notable decisions

- **D-16 — the converted artwork is never redistributed.** It stays out of the repo, out of any published build, and off any server this project runs; an end user generates it locally from their own legitimate installation. It remains Nexon/Sonov's intellectual property and is not licensed for public commercial redistribution. Generated art under `Assets/Art/Generated/` is gitignored accordingly.
- **D-07 — budget 8,000 triangles, 64 bones, 2 materials, 1024² textures.** Raised from 48 bones after measurement showed the source rigs are 40–58.
- **D-13 / D-14** — a prefab carries the rig its source files declare, and each format has exactly one parser.
- **D-15** — applying the converted textures (atlas packing, UV remap, per-race material) is deferred; this ticket converts and stops, so the prefabs are untextured.

## Carried forward, none blocking

- `code-review.md` Findings #2, #4, #5, #6 (MEDIUM / LOW); `verify.md` Improvements #1–#12
- Four deferrals share no ticket: D-15 texture application, D-16's end-user extraction path, Q-04 UI item icons, Q-05 `.svmap` terrain
- One known defect outside this ticket: T00007, a sparsely-animated clip (`humf_012_sit`) holds unanimated bones in a pose the clip was not authored against. Investigated, the candidate fix regressed every animation and was reverted; the ticket is parked with the root cause unknown.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
