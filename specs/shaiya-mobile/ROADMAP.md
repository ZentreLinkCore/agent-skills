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
| **T00004** | **3D Asset Pipeline & Character Visuals** | **DONE** | Extract & convert Shaiya `.3DC` meshes and `.ANI` animations into Unity Prefabs (Human, Elf, Vail, Nordein) with URP Lit shaders. |
| **T00005** | **Authoritative Network Client & Packet Bridge** | **DONE** | Build asynchronous TCP socket connection: Login handshake, server selection, character list retrieval, session store, packet serialization. |
| **T00006** | **Character Creation & Customization System** | **PENDING** | Full character creation flow: Faction (Light/Fury), Race, Class, Gender, Hair/Face/Height, 3D preview stage, name validation, and server create/delete packets (`0x0102`/`0x0103`). |
| **T00007** | **Character Texturing & Equipment Appearance** | **PENDING** | Resolve untextured models by applying diffuse texture atlas mapping from extracted Shaiya assets; dynamic equipment 3D mesh & texture swapping on wear/unwear; animation rest-pose fix. |
| **T00008** | **Combat, World Scene & Entity Synchronization** | **PENDING** | Map 1 (Keolloseu / Gliter) world terrain loading, server-authoritative joystick locomotion & reconciliation, orbit camera, monster sync & spawner, target locking, auto-attack, skill casting, and floating combat text. |
| **T00009** | **Inventory & Equipment Server Integration** | **PENDING** | Connect T00003 Card UI to live server packets: consume potions/scrolls (`0x0201`), slot rearrangement (`0x0202`), equip/unequip gear (`0x0203`), drop items (`0x0204`), and real-time stat recalculation. |
| **T00010** | **NPC Interaction, Quests & Merchant Shops** | **PENDING** | Tap-to-talk NPC proximity trigger, Quest dialogue modal (Accept/Progress/Turn-in), Merchant Shop UI (buy/sell with Gold), and Blacksmith / Lapis socketing & item enchantment interface. |
| **T00011** | **Social Systems: Mobile Chat, Party & Trade** | **PENDING** | Slide-out mobile chat drawer (All, Map, Trade, Party, Guild, Whisper), Party invite & health frames HUD, and 2-step player-to-player trade modal. |
| **T00012** | **Audio & Sound System (BGM & Combat SFX)** | **PENDING** | Zone background music (BGM) playback, 3D spatial combat audio (swords, spells, monster growls, level-up fanfare), UI touch feedback SFX, and volume settings. |
| **T00013** | **PvP, Bless of Teos & Battlefields** | **PENDING** | Faction PvP combat mechanics, Bless of Teos global gauge & faction buff synchronization, and Battlefield / Relic capture zone triggers. |
| **T00014** | **Performance Optimization, Settings & Android/iOS Release** | **PENDING** | Graphic settings (Low/Med/High, 30/60 FPS, draw distance, battery saver mode), shader pre-warming, texture streaming, and automated Android APK/AAB build pipeline. |

---

## Execution Principles
1. **Spec-First**: Every ticket starts with Given/When/Then acceptance criteria before any code is generated.
2. **Mobile Ergonomics**: All UI elements designed for two-thumb operation with min 48dp touch targets and Notch/Punch-hole Safe Area padding.
3. **Data Integrity**: Absolute parity with Shaiya EP5.4 / Core Server database definitions (`PS_GameDefs`).
4. **Performance Target**: Consistent 60 FPS, < 100 draw calls per frame, zero per-frame heap allocations (`GC.Alloc` = 0B) in gameplay loops.
