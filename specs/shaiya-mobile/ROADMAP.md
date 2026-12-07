# Shaiya Mobile — Iterative Development Roadmap

This document outlines the step-by-step ("anam-anam") ticket milestones for porting and building the **Shaiya Mobile** MMORPG client in Unity 3D & C#, governed by `.agents/rules/conditional/mobile-game.md`.

---

## Architecture Overview

```text
MSSQL Server (Backend)
  ├── PS_GameDefs (Items, Mobs, Skills, Quests) ──▶ Extractor (C# / CLI) ──▶ SQLite / JSON (Client Data)
  └── ps_game.exe / ps_login.exe (Authoritative) ──▶ Socket TCP Bridge ──▶ Unity Mobile Client
                                                                            ├── Input: Virtual Joystick & Action Wheel
                                                                            ├── UI: Safe Area + Mobile Card Modals
                                                                            ├── Combat: Target Lock, Movement, Casts
                                                                            └── Art: URP Shaders + Low Draw-Call Assets
```

---

## Ticket Milestones & Master Roadmap

| Ticket | Milestone Name | Status | Objective & Primary Deliverables |
| :--- | :--- | :--- | :--- |
| **T00001** | **Game Data Extraction & Mobile Models** | **DONE** | Extract `PS_GameDefs` (Items, Mobs, Skills) to SQLite & C# Data Models; export tool (`gamedefs.db`) and local data bridge. |
| **T00002** | **Unity Project Scaffold & Touch Controls** | **DONE** | Initialize URP project, Safe Area Canvas, Virtual Joystick, Thumb Action Wheel, and 60 FPS target. |
| **T00003** | **Mobile Card UI System** | **DONE** | Replace desktop multi-window clutter with thumb-friendly card modals: Inventory Grid, Equipment Sheet, Item Mall, HUD (HP/MP/SP). |
| **T00004** | **3D Asset Pipeline & Character Visuals** | **DONE** | Extract & convert Shaiya `.3DC` meshes, texture atlases, and `.ANI` animations into Unity Prefabs (Human, Elf, Vail, Nordein) with URP Lit shaders. |
| **T00005** | **Authoritative Network Client & Packet Bridge** | **DONE (In Review)** | Build asynchronous TCP socket connection: Login handshake, server selection, character list retrieval, session store, packet serialization (`32/35` ticked; `verify v5` PASS, `code-review v2` APPROVED; `TASK-34` manual check & `T00016`/`T00019` bugfixes pending merge). |
| **T00017** | **Character Select Redesign (Figma 35:21)** | **DONE** | 10-slot paged character carousel, currency bar, name/title/color controls, and dais preview layout (`v1.2` Done, merged in `0.8.0`). |
| **T00018** | **Faction Selection (Alliance of Light / Union of Fury)** | **DONE** | Faction selection step between Server Select and Character Select plus Change Faction flow (`v1.2` Done, merged in `0.9.0`). |
| **T00007** | **Character Creation & Deletion** | **IN PROGRESS** | Full character creation flow (race, class, gender, hair/face/height, 3D dais preview, name validation) and delete packets (`18/24` tasks built on branch `T00007`; spec `v1.3` Draft). |
| **T00015** | **Toast Notifications (Login & Character Select)** | **PENDING** | Top toast card for failures, session notices, and dev confirmations (`spec v1.0` Draft, not yet implemented). |
| **T00006** | **Combat, World Scene & Entity Synchronization** | **DONE** | Map 1 `.wld`/`.svmap`/`.SMOD` terrain/props/atmosphere/grass/sky/water, 759 monsters & 204 NPC models, server-authoritative locomotion & reconciliation, orbit camera, target lock & tap selection, skill casting & auto-attack, death/respawn (`DeathController` + `DeathRespawnPopup`), armor/cape/weapon/shield & mount riding visuals (`WorldMountPresenter`), `Weapon.Seff` spear `+5`–`+10` glow, PC HUD reskin & authored `ShaiyaPcInventoryModal` prefab, `count.png` floaters & `attack.EFT`/`DA_target_transformation.EFT` pooled VFX, and DevServer Map 1 simulation (`spec v1.2` Done, `plan rev 6` Done `52/52`; `EditMode 855/855` incl. `ArtPipeline`, `PlayMode 232/232`, `DevServer 74/74` pass; remaining PC VFX parity consolidated into `T00008`). |
| **T00008** | **Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity** *(Consolidated: T00008, T00009, T00010, T00020)* | **PENDING** | *(Former T00008 Combat/World & character texturing delivered in `T00004` & `T00006`.)* Consolidated milestone covering: (1) **Inventory & Equipment Server Integration** *(ex-T00009)* — connect `ShaiyaPcInventoryModal` / T00003 Card UI to live server mutation packets (`0x0201`–`0x0204`: consume potions/scrolls, slot rearrangement, equip/unequip gear, drop items, real-time stat recalculation); (2) **NPC Interaction, Quests & Merchant Shops** *(ex-T00010)* — tap-to-talk NPC proximity trigger (building on `T00006` Map 1 NPC spawning), Quest dialogue modal (Accept/Progress/Turn-in), Merchant Shop UI (buy/sell with Gold), and Blacksmith / Lapis socketing & item enchantment interface; (3) **PC VFX Parity Extension** *(ex-T00020, follow-up to `T00006 D-20`)* — remaining non-spear `Weapon.Seff` weapon types, weapon swing trails, skill/buff/monster/environment `.EFT` sequences, and exact native EFT/Seff particle scale/transform parity. |
| **T00011** | **Social Systems: Mobile Chat, Party & Trade** | **PENDING** | Slide-out mobile chat drawer (All, Map, Trade, Party, Guild, Whisper), Party invite & health frames HUD, and 2-step player-to-player trade modal. |
| **T00012** | **Audio & Sound System (BGM & Combat SFX)** | **PENDING** | Zone background music (BGM) playback, 3D spatial combat audio (swords, spells, monster growls, level-up fanfare), UI touch feedback SFX, and volume settings. |
| **T00013** | **PvP, Bless of Teos & Battlefields** | **PENDING** | Faction PvP combat mechanics, Bless of Teos global gauge & faction buff synchronization, and Battlefield / Relic capture zone triggers. |
| **T00014** | **Performance Optimization, Settings & Android/iOS Release** | **PENDING** | Graphic settings (Low/Med/High, `URP Render Scale`, 30/60 FPS, shadows off/low, draw distance, distant player/VFX culling, battery saver mode), shared `AnimatorController` per race/sex for armor sets, Remote CDN / Addressables resource patcher (small base APK + 3–5 GB chunked/resumable download with free-storage check before Login), `ASTC 6x6`/`ETC2` compression & on-demand `LoadAssetAsync`/`ReleaseAsset` for low-end 3–4 GB RAM devices, shader pre-warming, and automated Android APK/AAB build pipeline. |

> **Ticket Numbering Note:** Ticket folders on disk currently span `T00001`–`T00008` and `T00015`–`T00019` (`T00016` and `T00019` are bug investigations fixed on `T00005`). Milestone IDs `T00009`, `T00010`, and `T00020` have been merged into **`T00008`** and retired from the active backlog. Per `ticket-numbering.md`, new ad-hoc tickets allocate from `max + 1` (`T00020+`; note `T00020` was previously reserved for PC VFX Parity before merging into `T00008`), while `T00011`–`T00014` remain reserved milestone IDs until their specs are opened.

---

## Execution Principles
1. **Spec-First**: Every ticket starts with Given/When/Then acceptance criteria before any code is generated.
2. **Mobile Ergonomics**: All UI elements designed for two-thumb operation with min 48dp touch targets and Notch/Punch-hole Safe Area padding.
3. **Data Integrity**: Absolute parity with Shaiya EP5.4 / Core Server database definitions (`PS_GameDefs`).
4. **Performance Target**: Consistent 60 FPS, < 100 draw calls per frame, zero per-frame heap allocations (`GC.Alloc` = 0B) in gameplay loops.
