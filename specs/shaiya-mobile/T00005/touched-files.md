# Touched Files — Authoritative Network Client & Packet Bridge

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

Paths assume the Unity project sits at the **repository root**, matching T00001–T00004. Unresolved — see `context.md` §6; if `/webkit-specify` places the project in `shaiya-mobile/`, every row gains that prefix.

## 1. Modify

None. No Unity project and no network code exists: `Assets/`, `Assets/Scripts/Network/` checked → `ABSENT`. **No server file is modified by this ticket** — the mobile client adapts to the running protocol, so `Server Files/` is entirely read-only here.

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `Assets/Scripts/Network/AsyncSocketClient.cs` | Asynchronous TCP socket with a zero-allocation receive loop and reconnect | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/PacketReader.cs` | Reads framed packets off the stream into a reusable buffer | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/PacketWriter.cs` | Builds outbound packets without per-send allocation | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/PacketSerializer.cs` | AOT-safe (no reflection, no code emit) struct ↔ bytes mapping for IL2CPP | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/PacketCrypto.cs` | Handshake encryption / obfuscation handler | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/Opcodes.cs` | Opcode constants for this build's protocol | no opcode table found anywhere on disk |
| `Assets/Scripts/Network/LoginClient.cs` | Connects to `ps_login`, authenticates, receives the server list | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/GameClient.cs` | Connects to `ps_game`, character select, in-game packet exchange | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/MainThreadDispatcher.cs` | Marshals socket-thread callbacks onto Unity's main thread | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/SessionStore.cs` | Credentials and session token in the platform secure store, never plain prefs | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/NetworkConfig.cs` | Host and port configuration, since server configs carry no port | [Server Files/PSM_Client/Bin/Config/ps_login.ini:3](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_login.ini#L3) — `ServerPort` blank |
| `Assets/Scripts/Network/Network.asmdef` | Named assembly module required by `mobile-game.md` §2.E | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/State/PlayerState.cs` | Authoritative character state applied from packets | `Test-Path Assets/Scripts/Network` → False |
| `Assets/Scripts/Network/State/WorldState.cs` | Authoritative nearby-entity state applied from packets | `Test-Path Assets/Scripts/Network` → False |

Every new asset also ships its generated `.meta` file ([.agents/rules/conditional/mobile-game.md:66-68](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L66-L68)); `.meta` files are not listed row by row.

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `Server Files/PSM_Client/Bin/Config/ps_game.ini` | `GameVersion=0x11093000`, `GamePublicIP`, `MaxConnection=1000`, `GameName=Core` | The protocol version and endpoint the client must present and reach — [Server Files/PSM_Client/Bin/Config/ps_game.ini:13-17](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L13-L17) |
| `Server Files/PSM_Client/Bin/Config/ps_login.ini` | `MaxConnection=3000`, session hop, `PS_UserData` binding | Shows login is session-brokered, not direct to game — [Server Files/PSM_Client/Bin/Config/ps_login.ini:4-9](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_login.ini#L4-L9) |
| `Server Files/PSM_Client/Bin/Config/ps_session.ini` | `GameServerCount=1`, `Game01=Core` | The server-list payload the client parses after login — [Server Files/PSM_Client/Bin/Config/ps_session.ini:7-9](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_session.ini#L7-L9) |
| `Shaiya Core Client/Version.ini` | `ClientVersion=1.4.0`, `GameVersion=1`, `ServerVersion=1` | The version triplet the desktop client reports; the mobile client must stay compatible — [Shaiya Core Client/Version.ini:2-4](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/Version.ini#L2-L4) |
| `Shaiya Core Client/CONFIG.INI` `[LOGIN]` | `SERVER=0`, `LOGIN_ID_SAVE=TRUE` | Shows server selection and "remember me" already exist as client concepts — [Shaiya Core Client/CONFIG.INI:22-24](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L22-L24) |
| `.agents/config/shaiya-mobile.yml` | Post-release `sdev.dll` protocol-compatibility check | Names protocol drift as a release-gating concern — [.agents/config/shaiya-mobile.yml:31-33](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L31-L33) |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `Server Files/PSM_Client/Bin/ps_*.exe` | Server daemons are authoritative and shared with the live desktop client; the mobile client adapts to them |
| `Server Files/PSM_Client/Bin/sdev.dll`, `sdev-login.dll`, `sdev-db.dll` | Protocol hook DLLs: changing them breaks the desktop client and every connected player |
| `Server Files/PSM_Client/Bin/Config/` | Production server configuration (`ps_login.ini`, `ps_game.ini`, `ps_session.ini`, `ps_dbAgent.ini`) is read-only reference; it also carries DB account names |
| `Server Files/PSM_Client/Bin/Data/` | Server-side game data (`Map.ini`, `MobCreate.ini`, AI, Lua) belongs to the server |
| `Server Files/PSM_Server/`, `Log/`, `LogGather/`, `LogPatch/` | Service, patch and log trees: operational, not client code |
| `Shaiya Core Client/` | Legacy desktop client must keep connecting unchanged while the mobile client is built |
| `Database/*.bak` | Immutable server reference backups |
| `Assets/Scripts/Data/**`, `Assets/StreamingAssets/gamedefs.db` | T00001 owns the static data bridge; packets carry dynamic state only — [.agents/rules/conditional/mobile-game.md:47-48](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L47-L48) |
| `Assets/Scripts/Input/**`, `Assets/Scripts/Core/**` | T00002 owns the scaffold and input layer |
| `Assets/Scripts/UI/**`, `Assets/Prefabs/UI/**` | T00003 owns the card UI; T00005 supplies it state, never widgets |
| `Assets/Scripts/Combat/**`, `Assets/Scripts/Entities/**` | T00006 owns entity rendering and combat presentation |
| `Tools/`, `tools/`, `graphify-out/` | Vendored binaries and generated graph output |
| `.agents/specs/shaiya-mobile/ROADMAP.md` | Read-only to this skill; a scope change belongs to `/webkit-specify` |
| `Library/`, `Temp/`, `Obj/`, `Build/`, `Builds/`, `Logs/`, `.vs/` | Unity caches and build output: never tracked — [.agents/rules/conditional/mobile-game.md:69-70](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L69-L70) |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `Assets/Tests/EditMode/Network/PacketReaderTests.cs` | new | Framing: split packets across reads, two packets in one read, a zero-length body, and a length field exceeding the buffer (must reject, not over-read) |
| `Assets/Tests/EditMode/Network/PacketWriterTests.cs` | new | Byte-exact encoding of each field width and endianness; buffer reuse causes no cross-packet bleed |
| `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` | new | Round-trip struct ↔ bytes for each known opcode, and AOT safety (no reflection or dynamic emit on the path) |
| `Assets/Tests/EditMode/Network/PacketCryptoTests.cs` | new | Encrypt/decrypt round-trip and rejection of a tampered or truncated payload |
| `Assets/Tests/EditMode/Network/SessionStoreTests.cs` | new | Token written to the secure store, never to plain preferences, and cleared on logout |
| `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` | new | Handshake → auth → server list → character select against a scripted fake server, plus timeout, rejected credentials and mid-handshake disconnect |
| `Assets/Tests/PlayMode/Network/ReconnectTests.cs` | new | App backgrounding, Wi-Fi to cellular handover and socket drop each reconnect without duplicating state |

Three caveats for `/webkit-specify`: `testing.md` records no Unity Test Framework convention (its tables are PHPUnit and web-frontend only — [.agents/rules/conditional/testing.md:11](file:///C:/ShaiyaServer/.agents/rules/conditional/testing.md#L11)); the opcode and crypto tests cannot be written until the protocol questions in `context.md` §6 are answered; and a scripted fake server is required because no reachable live server exists today (`GamePublicIP=127.0.0.1` with blank ports, and `PS_GameDefs` in `RECOVERY_PENDING` per [T00001/context.md:37](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/context.md#L37)). Packet captures used in tests must never contain real account credentials — `.claude/rules/security-baseline.md`.
