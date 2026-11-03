# Ticket Context — Authoritative Network Client & Packet Bridge

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Feature | Authoritative Network Client & Packet Bridge |
| Request | /webkit-context T00005 — map the remaining ROADMAP milestone, one ticket per number |
| Context Run | v1.0 — 2026-10-25 — initial |
| Graphify | used — no match: the graph holds 0 `.cs` or network nodes (only server Lua, AI `.H`, JSON, `.mjs`) · commands: `explain "VirtualJoystick" --all` ×1 (no node), graph composition scan ×1 |

---

## 1. Purpose (as requested)

Connect the Unity mobile client to the live Shaiya server stack over asynchronous TCP sockets: handshake and authenticate against `ps_login.exe`, pass through the session server to a game server, and then exchange encrypted binary packets with `ps_game.exe` for character select and all in-game state. This is the ticket that makes the client authoritative rather than a local mock — every dynamic value the card UI shows and every entity the combat layer renders arrives through this bridge. The server side already runs and is not modified by this work; the client half does not exist in any form.

## 2. Project Facts That Matter

- Project is `shaiya-mobile` (Unity 3D / C# Mobile); specs live in `.agents/specs/shaiya-mobile/` — [.agents/rules/core/project-gate.md:13](file:///C:/ShaiyaServer/.agents/rules/core/project-gate.md#L13)
- Network code belongs in `Assets/Scripts/Network/` — authoritative socket client, packet serialisation, login/auth bridge — [.agents/rules/conditional/mobile-game.md:13](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L13)
- `Network.asmdef` is a named assembly module in its own right — [.agents/rules/conditional/mobile-game.md:65](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L65)
- **The client never connects to MSSQL** and never stores database credentials; static definitions come from the local SQLite bridge, and all dynamic state comes over packets — [.agents/rules/conditional/mobile-game.md:43-48](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L43-L48)
- Zero-allocation discipline applies to the receive loop: no per-frame allocations, no string concatenation in `Update` — [.agents/rules/conditional/mobile-game.md:52-55](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L52-L55)
- No tokens or PII in `localStorage`/`sessionStorage`; on mobile, credentials and session tokens belong in the platform secure store — `.claude/rules/security-baseline.md` (Frontend)
- Validate every input and never trust client-side state: the server is authoritative, and the client must treat every inbound packet as untrusted bytes — `.claude/rules/security-baseline.md`
- iOS IL2CPP requires AOT-safe code: no runtime code emit in serialisation — [.agents/rules/conditional/mobile-game.md:47](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L47) (as applied in T00001's context)
- The post-release checklist for this project explicitly calls out packet protocol compatibility with the server's `sdev.dll` hooks — [.agents/config/shaiya-mobile.yml:31-33](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L31-L33)

## 3. Key Findings

- **Entry point:** none exists — there is no Unity project and no network code; every target path checked → `ABSENT`
- **The server stack is three separate daemons**, each a connection target or hop: `ps_login.exe`, `ps_session.exe`, `ps_game.exe`, alongside `ps_dbAgent.exe`, `ps_gameLog.exe` and `ps_userLog.exe` — [Server Files/PSM_Client/Bin/](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/)
- **The protocol version the client must present is recorded:** `GameVersion=0x11093000` — [Server Files/PSM_Client/Bin/Config/ps_game.ini:16](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L16)
- **`ServerPort` is blank in every server config** (`ps_login.ini:3`, `ps_game.ini:3`, `ps_session.ini:3`), so the listening ports are compiled into the executables and are not discoverable from configuration — [Server Files/PSM_Client/Bin/Config/ps_login.ini:3](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_login.ini#L3)
- Connection capacity differs by role: login accepts `MaxConnection=3000`, game accepts `MaxConnection=1000` — [Server Files/PSM_Client/Bin/Config/ps_login.ini:4](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_login.ini#L4), [Server Files/PSM_Client/Bin/Config/ps_game.ini:4](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L4)
- **The login flow is session-brokered:** `ps_login` connects to `Session=127.0.0.1`, and the session server advertises the game server list (`GameServerCount=1`, `Game01=Core`) — [Server Files/PSM_Client/Bin/Config/ps_session.ini:7-9](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_session.ini#L7-L9)
- Credentials live only on the server side: login reads `PS_UserData`, game reads `PS_GameDefs` and `PS_GameData`, each with its own DB account — [Server Files/PSM_Client/Bin/Config/ps_login.ini:9](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_login.ini#L9), [Server Files/PSM_Client/Bin/Config/ps_game.ini:11-12](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L11-L12)
- The public endpoint clients are told to reach is currently loopback: `GamePublicIP=127.0.0.1` — [Server Files/PSM_Client/Bin/Config/ps_game.ini:15](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L15)
- **Three `sdev` DLLs hook the protocol**: `sdev.dll`, `sdev-login.dll`, `sdev-db.dll` — this build's packet behaviour is modified relative to stock Shaiya, so a stock EP5.4 packet reference is not automatically correct — [Server Files/PSM_Client/Bin/](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/)
- The legacy client advertises its own version separately from the protocol version: `ClientVersion=1.4.0`, `GameVersion=1`, `ServerVersion=1` — [Shaiya Core Client/Version.ini:2-4](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/Version.ini#L2-L4)
- **No packet structure definition exists anywhere on disk**: no opcode table, struct header, or `.h` packet layout was found outside the server binaries — searches across `Server Files/` and `Shaiya Core Client/` returned only AI function headers and configuration
- A monitor port is defined but disabled on all three daemons (`Enable=0`, `Port=50000`), so it is not an available diagnostic channel — [Server Files/PSM_Client/Bin/Config/ps_game.ini:21-23](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L21-L23)

## 4. Rules That Apply

- `conditional/mobile-game.md` §1 (`Assets/Scripts/Network/` layout), §2.C (never connect the client to MSSQL; static vs dynamic data split), §2.D (zero-allocation receive loop), §2.E (`Network.asmdef`) — the governing rule.
- `core/security-baseline.md` — treat every inbound packet as untrusted input; credentials and session tokens in the platform secure store, never in plain preferences; never log or broadcast PII.
- `conditional/realtime.md` — the router row for event and channel work; read for the project's realtime conventions before designing the receive loop.
- `conditional/code-quality.md` — C# naming, smallest diff, XML docstrings.
- `conditional/testing.md` "Every Code Change Ships With a Test (MANDATORY)".
- `conditional/versioning.md` with `.agents/config/shaiya-mobile.yml` — including its post-release `sdev.dll` protocol-compatibility check.
- `core/git-workflow.md` — branch `T00005` before the first edit (see Risks).

## 5. Risks

- **The wire protocol is undocumented and must be derived from running binaries.** No opcode table or packet struct exists on disk; the authority is `ps_game.exe` plus the `sdev` hook DLLs, so every packet layout is an empirical finding until proven against a live server — [Server Files/PSM_Client/Bin/](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/)
- **This build is modified, so public Shaiya references may be wrong.** `sdev.dll`, `sdev-login.dll` and `sdev-db.dll` hook login, game and database paths; the ServerConfig additions (reward bar, roulette) imply custom packets with no public documentation — [Server Files/PSM_Client/Bin/Data/ServerConfig.ini:4-5](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/ServerConfig.ini#L4-L5)
- **Listening ports are unknown.** Every `ServerPort` is blank, so the client cannot be configured from these files alone and the ports must be observed from a running server or read out of the binaries — [Server Files/PSM_Client/Bin/Config/ps_login.ini:3](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_login.ini#L3)
- **Encryption scheme is unidentified.** The ROADMAP names an "Encryption Handler" deliverable, but no cipher, key exchange, or key material was found in configuration; getting this wrong means the handshake silently fails with no readable error — [.agents/specs/shaiya-mobile/ROADMAP.md:29](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L29)
- **No server is currently reachable for testing.** `GamePublicIP=127.0.0.1` with blank ports, and T00001 already found the `PS_GameDefs` database in `RECOVERY_PENDING` with its MDF unmounted, so the stack is not in a runnable state as it stands — [.agents/specs/shaiya-mobile/T00001/context.md:37](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/context.md#L37)
- **Credential handling is a security-critical path.** Account passwords cross this code; `security-baseline.md` requires the platform secure store and forbids logging them, and a packet dump written during debugging would capture them — `.claude/rules/security-baseline.md`
- **Blocked on T00002.** The socket client needs the project, assembly definitions and main-thread dispatch model the scaffold establishes — [.agents/specs/shaiya-mobile/T00002/touched-files.md:26-33](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/touched-files.md#L26-L33)
- **No git repository.** `git rev-parse --is-inside-work-tree` returns `fatal: not a git repository`, so the Mandatory Branch Gate cannot create branch `T00005` — `git rev-parse --is-inside-work-tree`
- **IL2CPP/AOT constraints bite hardest here.** Reflection-based or code-emitting serialisers fail on iOS, so the packet serialiser must be hand-written or source-generated — [.agents/rules/conditional/mobile-game.md:47](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L47)

## 6. Open Questions

- What TCP ports do `ps_login.exe`, `ps_session.exe` and `ps_game.exe` listen on? Every `ServerPort` key is blank.
- What is the packet framing — header size, length field width, endianness, opcode width — and is there an authoritative opcode list for this build?
- Which encryption or obfuscation does the handshake use, and is key material exchanged or derived from the `GameVersion=0x11093000` constant?
- What exactly do the three `sdev` DLLs change relative to stock Shaiya EP5.4? Without this, public protocol references cannot be trusted.
- Is there a test server instance the client can authenticate against, and can the `PS_GameDefs` / `PS_GameData` databases be restored so the stack runs?
- Does the mobile client connect directly to `ps_login`/`ps_game`, or is a gateway or proxy intended between them (relevant given mobile networks, NAT and reconnection)?
- How should the client behave on mobile-specific network events — app backgrounding, Wi-Fi to cellular handover, and socket timeouts? None of these exist in the desktop client's model.
- Where are account credentials and the session token stored between launches, and is "remember me" (`LOGIN_ID_SAVE=TRUE` on desktop) in scope?

<!-- Run history -->
