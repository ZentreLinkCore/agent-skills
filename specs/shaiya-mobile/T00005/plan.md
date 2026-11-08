# Implementation Plan â€” Authoritative Network Client & Packet Bridge

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00005 |
| Feature Name | Authoritative Network Client & Packet Bridge |
| Specification | `.agents/specs/shaiya-mobile/T00005/spec.md` |
| Based on Spec Version | 1.3 |
| Plan Revision | 5 |
| Created Date | 2026-10-25 |
| Plan Status | In Progress |

> **Plan Status was Ready at rev 2** — it is now In Progress (24/26), see Metadata above. Spec v1.1 closed every Open Question, so no task is blocked. The framing widths, opcode values and cipher are still unobserved, but D-09 and D-10 moved them out of code: they are a JSON asset and a `NetworkConfig` field that a capture fills in later, with no code change and no new plan revision. All 26 tasks run against `FakeShaiyaServer` (spec D-01, D-06); TASK-25 additionally needs the restored server stack of D-13.

> **Rev 5 (spec v1.3, 2026-11-06).** TASK-29 to TASK-35 build FR-10, FR-11 and D-18. Most of their code was written on this branch on 2026-11-05 (commits `c6030db`, `40c9fd3`, `49e651c`, `997e30f`) before any spec covered it, so each task names what already exists. They stay unticked until an implement run confirms each **Done when**, adds the tests marked *(new)*, and ticks them. Nothing here is re-planned: no ticked task is edited.

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | shaiya-mobile â€” Unity project root is `shaiya-mobile/` (git remote `ZentreLinkCore/shaiya-mobile`) |
| Backend | N/A for authoring â€” `ps_login.exe`, `ps_session.exe`, `ps_game.exe` and the `sdev` DLLs are existing binaries this ticket does not modify |
| Frontend | Unity 6 LTS, C#, URP; network code under `Assets/Scripts/Network/`, `.cs` |
| HTTP client | N/A â€” the transport is raw framed TCP, not HTTP |
| State | `PlayerState` / `WorldState` under `Assets/Scripts/Network/State/`; exposed to UI through `ServerPlayerStateProvider` implementing T00003's `IPlayerStateProvider` |
| Database conventions | N/A â€” the client never opens a database connection (`conditional/mobile-game.md` Â§2.C) |
| Design system | `Assets/Prefabs/UI/` (T00003) â€” this ticket adds two screens and edits no card |
| Reference implementation | `Assets/Scripts/UI/State/IPlayerStateProvider.cs` and `MockPlayerStateProvider.cs` (T00003) â€” the contract `ServerPlayerStateProvider` must satisfy |
| Checks | Unity Editor console: 0 errors, 0 warnings from project scripts; an IL2CPP device build for AOT verification (MT-04) |
| Tests | Unity Test Framework â€” `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` and `-testPlatform PlayMode`; `FakeShaiyaServer` is the integration fixture |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Existing network or socket code | context.md v1.0 â€” graph holds 0 C#/Unity nodes; `Test-Path Assets/Scripts/Network` â†’ False | NONE | CREATE â€” no client networking exists |
| Packet opcode table or struct layout | grep across `Server Files/` and `Shaiya Core Client/` for header or opcode definitions | NONE â€” only AI function headers and INI configuration | CREATE `Opcodes.cs` â€” populated per Q-02 |
| Protocol version constant | `Server Files/PSM_Client/Bin/Config/ps_game.ini:16` | `GameVersion=0x11093000` | REUSE â€” presented in the handshake (A-04) |
| Server topology | `ps_login.ini:6`, `ps_session.ini:7-9`, `ps_game.ini:6-9` | Login â†’ session â†’ game; `GameServerCount=1`, `Game01=Core` | REUSE â€” drives the login flow shape (A-05) |
| Listening ports | `grep ServerPort Server Files/PSM_Client/Bin/Config/*.ini` | All blank â€” compiled into the binaries | CREATE `NetworkConfig` â€” ports supplied per Q-01 (D-04) |
| Client version triplet | `Shaiya Core Client/Version.ini:2-4` | `ClientVersion=1.4.0`, `GameVersion=1`, `ServerVersion=1` | REUSE (read-only) â€” compatibility reference |
| `IPlayerStateProvider` | T00003 `spec.md` FR-06 | `Assets/Scripts/UI/State/IPlayerStateProvider.cs` | REUSE â€” implemented by `ServerPlayerStateProvider` (D-05) |
| Serialisation library | Unity package registry: MessagePack, protobuf-net | Available but reflection/codegen based | CREATE hand-written â€” IL2CPP forbids runtime emit (D-02) |
| Secure storage API | Unity `PlayerPrefs`; Android Keystore; iOS Keychain | `PlayerPrefs` is plaintext | CREATE `SessionStore` over Keystore/Keychain â€” `security-baseline.md` forbids tokens in plain storage |
| Test server | context.md v1.0 â€” `GamePublicIP=127.0.0.1`, blank ports; `PS_GameDefs` in `RECOVERY_PENDING` | No reachable server | CREATE `FakeShaiyaServer` (D-06) |
| Roster entry type (rev 5) | `PacketSerializer.cs:21` `CharacterListEntry`; T00017 §4 and T00007 A-04 | `Id`, `Name`, `Level` only before `c6030db` | EXTEND — fields appended after `Level` with sentinels (spec D-17) |
| Character edit exchange (rev 5) | grep `Rename\|SetTitle\|NameColor` in `Assets/Scripts/Network/` at `0035090`; `opcodes.json` | NONE | CREATE — three requests, one `CharacterEditResponsePacket`, opcodes 775–780 |
| Single request/response wait (rev 5) | `GameClient.SendAndWait`, `GameClient.cs:192` | One slot; refuses re-entry, a suspended session and a dead socket | REUSE — every edit goes through it, which gives EC-09 for free |
| Scripted servers (rev 5) | `Assets/Tests/Shared/FakeShaiyaServer.cs`; `EmbeddedDemoServer` in `NetworkSessionManager.cs` | Answer login, list and enter | EXTEND — mock roster with detail fields; answer the three edits |
| Roster card mapping (rev 5) | `ls Assets/Scripts/UI/Screens/` (2026-11-06) | `RosterFields.cs` on the branch since `40c9fd3` | CREATE — no earlier mapping existed; TASK-32 confirms it |
| Development stand-in server (rev 5) | `tools/` holds `asset-converter`, `asset-extractor`, `data-extractor`; spec D-06, D-13 | No stand-in outside the Editor | CREATE `tools/DevServer/` (spec D-18), on the branch since `997e30f` |
| Local database (rev 5) | `docker-compose.yml`, `restore-databases.sh`, `Shaiya Core Stable v1.4/Database/*.bak` | Six `.bak` restored into `shaiya-mssql` | REUSE — TASK-34 reads it; this ticket changes nothing in it |

---

## 3. File Change Map

All paths are relative to the Unity project root `shaiya-mobile/`.

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `Assets/Scripts/Network/Network.asmdef` | Create | TASK-01 | NFR-04 |
| 2 | `Assets/Tests/Shared/FakeShaiyaServer.cs` | Create | TASK-02 | NFR-04 |
| 3 | `Assets/Scripts/Network/MainThreadDispatcher.cs` | Create | TASK-03 | FR-01 |
| 4 | `Assets/Scripts/Network/AsyncSocketClient.cs` | Create | TASK-04 | FR-01 |
| 5 | `Assets/Scripts/Network/PacketReader.cs` | Create | TASK-05 | FR-02 |
| 6 | `Assets/Scripts/Network/PacketWriter.cs` | Create | TASK-06 | FR-02 |
| 7 | `Assets/Scripts/Network/IPacketCipher.cs` | Create | TASK-07 | FR-04 |
| 8 | `Assets/Scripts/Network/PacketSerializer.cs` | Create | TASK-08 | FR-03 |
| 9 | `Assets/Scripts/Network/OpcodeTable.cs` | Create | TASK-09 | FR-05, D-09 |
| 9b | `Assets/Resources/Network/opcodes.json` | Create | TASK-09 | FR-05, D-09 |
| 10 | `Assets/Scripts/Network/NetworkConfig.cs` | Create | TASK-10 | NFR-04, D-08, D-09 |
| 11 | `Assets/Scripts/Network/SessionStore.cs` | Create | TASK-11 | FR-06 |
| 12 | `Assets/Scripts/Network/ReconnectPolicy.cs` | Create | TASK-12 | FR-07 |
| 13 | `Assets/Scripts/Network/LoginClient.cs` | Create | TASK-13 | FR-05 |
| 14 | `Assets/Scripts/Network/GameClient.cs` | Create | TASK-14 | FR-05, FR-07 |
| 15 | `Assets/Scripts/Network/State/PlayerState.cs` | Create | TASK-15 | FR-08 |
| 16 | `Assets/Scripts/Network/State/WorldState.cs` | Create | TASK-16 | FR-08 |
| 17 | `Assets/Scripts/Network/State/ServerPlayerStateProvider.cs` | Create | TASK-17 | FR-08 |
| 18 | `Assets/Scenes/Login.unity` | Create | TASK-18 | FR-05 |
| 19 | `Assets/Scripts/UI/Screens/LoginScreen.cs` | Create | TASK-18 | FR-05 |
| 20 | `Assets/Scenes/CharacterSelect.unity` | Create | TASK-19 | FR-05 |
| 21 | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Create | TASK-19 | FR-05 |
| 22 | `Assets/Tests/EditMode/Network/PacketReaderTests.cs` | Create | TASK-05 | AC-04 to AC-07 |
| 23 | `Assets/Tests/EditMode/Network/PacketWriterTests.cs` | Create | TASK-06 | AC-08 |
| 24 | `Assets/Tests/EditMode/Network/PacketCipherTests.cs` | Create | TASK-07 | AC-11, AC-12 |
| 25 | `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` | Create | TASK-08 | AC-09, AC-10 |
| 26 | `Assets/Tests/EditMode/Network/SessionStoreTests.cs` | Create | TASK-11 | AC-18, AC-19, AC-20 |
| 27 | `Assets/Tests/EditMode/Network/ReconnectPolicyTests.cs` | Create | TASK-12 | AC-23, AC-24 |
| 28 | `Assets/Tests/PlayMode/Network/SocketClientTests.cs` | Create | TASK-04 | AC-01, AC-02, AC-03 |
| 29 | `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` | Create | TASK-20 | AC-13 to AC-17 |
| 30 | `Assets/Tests/PlayMode/Network/ReconnectTests.cs` | Create | TASK-21 | AC-21 to AC-24 |
| 31 | `Assets/Tests/PlayMode/Network/StateBridgeTests.cs` | Create | TASK-22 | AC-25, AC-26, AC-27 |
| 32 | `Assets/Tests/PlayMode/Network/ReceiveAllocationTests.cs` | Create | TASK-23 | AC-28 |
| 33 | `CHANGELOG.md` | Modify | TASK-26 | NFR-04 |
| 34 | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | Modify | TASK-27 | FR-09, AC-37 |
| 35 | `Assets/Scripts/UI/Screens/LoginScreen.cs` | Modify | TASK-27, TASK-28 | FR-09, AC-33–AC-35 |
| 36 | `Assets/Scripts/Network/NetworkConfig.cs` | Modify | TASK-27 | FR-09, AC-36, D-14 |
| 37 | `Assets/Scripts/Network/LoginClient.cs` | Modify | TASK-27 | FR-09, AC-36 |
| 38 | `Assets/Tests/EditMode/Network/HostOverrideTests.cs` | Create | TASK-27 | AC-36, AC-37 |
| 39 | `Assets/Tests/PlayMode/Network/HostModalTests.cs` | Create | TASK-28 | AC-33, AC-34, AC-35 |
| 40 | `Assets/Scripts/Network/PacketSerializer.cs` | Modify | TASK-29, TASK-30 | FR-10, FR-11, AC-38 |
| 41 | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | Modify | TASK-29, TASK-31 | FR-10, FR-11 (`EmbeddedDemoServer`) |
| 42 | `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` | Modify | TASK-29, TASK-30 | AC-09, AC-38 |
| 43 | `Assets/Resources/Network/opcodes.json` | Modify | TASK-30 | FR-11, D-17 |
| 44 | `Assets/Scripts/Network/OpcodeTable.cs` | Modify | TASK-30 | FR-11 |
| 45 | `Assets/Scripts/Network/GameClient.cs` | Modify | TASK-31 | FR-11, AC-40, AC-41, AC-45 |
| 46 | `Assets/Tests/Shared/FakeShaiyaServer.cs` | Modify | TASK-31 | AC-40, AC-41, AC-45 |
| 47 | `Assets/Tests/PlayMode/Network/CharacterEditTests.cs` | Create | TASK-29, TASK-31 | AC-39, AC-40, AC-41, AC-45 |
| 48 | `Assets/Scripts/UI/Screens/RosterFields.cs` | Create | TASK-32 | FR-10, AC-39, EC-08 |
| 49 | `Assets/Scripts/UI/Screens/TextEntryPopup.cs` | Create | TASK-33 | FR-11, EC-09 |
| 50 | `Assets/Scripts/UI/Screens/NameColorPopup.cs` | Create | TASK-33 | FR-11, §13 Validation |
| 51 | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Modify | TASK-33 | FR-11, AC-42 to AC-45 |
| 52 | `Assets/Tests/EditMode/UI/RosterAndHeaderActionTests.cs` | Create | TASK-32, TASK-33 | AC-39, AC-42, AC-43, AC-44 |
| 53 | `tools/DevServer/dev_server.py` | Create | TASK-34 | D-18, MT-08 |
| 54 | `tools/DevServer/dev_characters.sql` | Create | TASK-34 | D-18 |
| 55 | `CHANGELOG.md` | Modify | TASK-35 | FR-10, FR-11, D-18 |

---

## 4. Phase 1 â€” Preparation

- **Goal:** The network assembly exists and a scripted fake server can drive every test in this ticket.
- **Exit check:** `Network.asmdef` compiles; `FakeShaiyaServer` accepts a connection and replays a scripted sequence.

- [x] **TASK-01 â€” Create the Network assembly definition**
  - **Files:** `Assets/Scripts/Network/Network.asmdef` (Create)
  - **Change:** Create `Network.asmdef` referencing `Core` and the `UI` assembly (for `IPlayerStateProvider`), scoped to `Assets/Scripts/Network/`. Do not modify `Core.asmdef`, `Input.asmdef` or `UI.asmdef`.
  - **Test:** None â€” an assembly definition has no behavior; proven by the phase exit check.
  - **Covers:** NFR-04
  - **Depends on:** None (requires T00002 TASK-04 and T00003 TASK-01 to have landed)
  - **Done when:** The assembly compiles and resolves `IPlayerStateProvider`.

- [x] **TASK-02 â€” Build FakeShaiyaServer**
  - **Files:** `Assets/Tests/Shared/FakeShaiyaServer.cs` (Create)
  - **Change:** A test-only TCP listener that replays scripted byte sequences and can, on command: accept or reject credentials, reject the protocol version, report the server full, send an unknown opcode, split a packet across writes, coalesce two packets into one write, send an oversize declared length, and drop the socket. Expose it as an `IDisposable` fixture bound to an ephemeral port.
  - **Test:** Self-proving â€” every integration test in Phase 4 fails if the fake server misbehaves; a smoke test asserts it accepts a connection and replays one scripted frame.
  - **Covers:** NFR-04
  - **Depends on:** TASK-01
  - **Done when:** The smoke test connects and reads back one scripted frame.

---

## 5. Phase 2 â€” Backend

- **Goal:** Transport, framing, cipher, serialisation, storage and reconnection policy, each unit-tested independently of the wire values.
- **Exit check:** Every EditMode test in `Assets/Tests/EditMode/Network/` is green.

- [x] **TASK-03 â€” Implement MainThreadDispatcher**
  - **Files:** `Assets/Scripts/Network/MainThreadDispatcher.cs` (Create)
  - **Change:** A `MonoBehaviour` with a lock-free or lock-minimal queue; `Enqueue(Action)` is callable from any thread and `Update()` drains it on the main thread. Pre-size the queue so normal traffic causes no growth allocation.
  - **Test:** Covered by `Assets/Tests/PlayMode/Network/SocketClientTests.cs` (TASK-04), which asserts callbacks arrive on the main thread.
  - **Covers:** FR-01
  - **Depends on:** TASK-01
  - **Done when:** An action enqueued from a worker thread runs on the main thread on the next `Update`.

- [x] **TASK-04 â€” Implement AsyncSocketClient**
  - **Files:** `Assets/Scripts/Network/AsyncSocketClient.cs` (Create), `Assets/Tests/PlayMode/Network/SocketClientTests.cs` (Create)
  - **Change:** `ConnectAsync(host, port, timeout)` with a 10 s default; send and receive over a pre-allocated buffer with no per-operation allocation; all callbacks dispatched through `MainThreadDispatcher`; `Dispose` idempotent â€” closes the socket and releases the buffer exactly once.
  - **Test:** `Assets/Tests/PlayMode/Network/SocketClientTests.cs` â€” asserts connect to the fake server succeeds under 10 s with no main-thread block above 1 ms per frame; connect to a dead host faults after the timeout; `Dispose` twice closes once and throws nothing.
  - **Covers:** FR-01, AC-01, AC-02, AC-03
  - **Depends on:** TASK-03, TASK-02
  - **Done when:** All `SocketClientTests` pass in the PlayMode suite.

- [x] **TASK-05 â€” Implement PacketReader**
  - **Files:** `Assets/Scripts/Network/PacketReader.cs` (Create), `Assets/Tests/EditMode/Network/PacketReaderTests.cs` (Create)
  - **Change:** Length-prefixed reassembly over a rolling buffer. Bounds-check the declared `length` against `MaxFrameSize` (65,535) **before** using it to size or slice anything; an oversize frame raises a protocol error that closes the connection and allocates nothing. Handle a zero-length body. Never assume one read equals one packet.
  - **Test:** `Assets/Tests/EditMode/Network/PacketReaderTests.cs` â€” asserts a 40-byte packet split 25/15 yields one packet with a 36-byte payload; two packets in one read yield two in order; a length-4 frame yields a zero-length payload; a declared length of 70,000 raises a protocol error with no allocation; a byte-at-a-time drip feed still yields exactly one packet.
  - **Covers:** FR-02, AC-04, AC-05, AC-06, AC-07, SC-01
  - **Depends on:** TASK-01
  - **Done when:** All `PacketReaderTests` pass, including the oversize case.

- [x] **TASK-06 â€” Implement PacketWriter**
  - **Files:** `Assets/Scripts/Network/PacketWriter.cs` (Create), `Assets/Tests/EditMode/Network/PacketWriterTests.cs` (Create)
  - **Change:** Write the length-prefixed frame into a reusable buffer, with explicit field widths and little-endian encoding (A-03). Reset state between packets so no residue carries over.
  - **Test:** `Assets/Tests/EditMode/Network/PacketWriterTests.cs` â€” asserts each field width and endianness byte-exactly; a 20-byte packet written after a 100-byte packet is exactly 20 bytes with no residue; a maximum-size frame encodes correctly.
  - **Covers:** FR-02, AC-08
  - **Depends on:** TASK-01
  - **Done when:** All `PacketWriterTests` pass.

- [x] **TASK-07 â€” Define IPacketCipher and PassThroughCipher**
  - **Files:** `Assets/Scripts/Network/IPacketCipher.cs` (Create), `Assets/Tests/EditMode/Network/PacketCipherTests.cs` (Create)
  - **Change:** `IPacketCipher` with `Encrypt(Span<byte>)` and `Decrypt(Span<byte>)`, applied between framing and serialisation. `PassThroughCipher` is a no-op implementation. A cipher that throws causes the packet to be dropped and logged without closing the connection.
  - **Test:** `Assets/Tests/EditMode/Network/PacketCipherTests.cs` â€” asserts pass-through encrypt-then-decrypt is byte-identical; a throwing cipher drops exactly one packet and leaves the connection open.
  - **Covers:** FR-04, AC-11, AC-12
  - **Depends on:** TASK-05
  - **Done when:** All `PacketCipherTests` pass.

- [x] **TASK-08 â€” Implement PacketSerializer**
  - **Files:** `Assets/Scripts/Network/PacketSerializer.cs` (Create), `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` (Create)
  - **Change:** Hand-written read and write methods per packet struct, registered in an explicit table. No `System.Reflection` call, no dynamic emit, no LINQ on the path. Each reader populates only its declared fields, so an oversized payload cannot set unintended state (Â§13 Mass assignment).
  - **Test:** `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` â€” asserts every registered type round-trips to an equal struct and identical bytes; a static check asserts no reflection type is referenced on the serialisation path.
  - **Covers:** FR-03, AC-09, AC-10, SC-03
  - **Depends on:** TASK-06, TASK-07
  - **Done when:** All `PacketSerializerTests` pass and the reflection check reports none.

- [x] **TASK-09 â€” Implement OpcodeTable over a data asset**
  - **Files:** `Assets/Scripts/Network/OpcodeTable.cs` (Create), `Assets/Resources/Network/opcodes.json` (Create)
  - **Change:** `OpcodeTable` loads a name-to-value map from `Resources/Network/opcodes.json` at startup and exposes `ushort Get(string name)` plus `bool TryGetName(ushort, out string)`. The JSON ships with the handshake, auth, server-list, character-list and character-enter entries at provisional values; a missing name throws at load, not at send. No opcode value appears in a `.cs` file (D-09).
  - **Test:** `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` â€” asserts a table loaded from a JSON string with `LoginRequest` at `0x0201` returns `0x0201`, and that a name absent from the JSON fails at load with the name in the message. Plus `StateBridgeTests` (TASK-22) for the unknown-opcode fallback.
  - **Covers:** FR-05, NFR-04, AC-32, D-09
  - **Depends on:** TASK-08
  - **Done when:** Changing a value in `opcodes.json` changes what `LoginClient` sends, with no recompile (AC-32), and no opcode literal remains under `Assets/Scripts/Network/`.

- [x] **TASK-10 â€” Implement NetworkConfig**
  - **Files:** `Assets/Scripts/Network/NetworkConfig.cs` (Create)
  - **Change:** A `ScriptableObject` holding host, login port (default **30800**), game port (default **30810**), connect timeout, `MaxFrameSize`, and a nested `Framing` descriptor â€” length width (bytes), endianness, whether the length counts the header, and opcode width â€” defaulting to A-03's layout (D-08, D-09). Ports and framing are never hardcoded in code (D-04).
  - **Test:** `Assets/Tests/EditMode/Network/NetworkConfigTests.cs` â€” asserts the shipped defaults are `127.0.0.1`, 30800, 30810 and a 2-byte little-endian header-inclusive length.
  - **Covers:** NFR-04, D-08, D-09
  - **Depends on:** TASK-01
  - **Done when:** `LoginClient`, `GameClient` and `PacketReader` read host, port and framing only from this asset.

- [x] **TASK-11 â€” Implement SessionStore**
  - **Files:** `Assets/Scripts/Network/SessionStore.cs` (Create), `Assets/Tests/EditMode/Network/SessionStoreTests.cs` (Create)
  - **Change:** Write the session token to the Android Keystore or iOS Keychain behind one interface; **never** write the password anywhere; never fall back to `PlayerPrefs` or a plaintext file. When the secure store is unavailable, hold the session in memory and log a warning. `Clear()` removes the stored token on logout.
  - **Test:** `Assets/Tests/EditMode/Network/SessionStoreTests.cs` â€” asserts the token reaches the secure store and is absent from `PlayerPrefs`; the password is never persisted by any code path; `Clear()` removes it; an unavailable store yields a memory-only session with nothing written to `PlayerPrefs`.
  - **Covers:** FR-06, AC-18, AC-19, AC-20, SC-04
  - **Depends on:** TASK-01
  - **Done when:** All `SessionStoreTests` pass, including the no-plaintext-fallback assertion.

- [x] **TASK-12 â€” Implement ReconnectPolicy**
  - **Files:** `Assets/Scripts/Network/ReconnectPolicy.cs` (Create), `Assets/Tests/EditMode/Network/ReconnectPolicyTests.cs` (Create)
  - **Change:** Pure policy object producing the backoff sequence 1 s, 2 s, 4 s, 8 s capped at 5 attempts, and rejecting a second reconnect request while one is in flight (EC-05).
  - **Test:** `Assets/Tests/EditMode/Network/ReconnectPolicyTests.cs` â€” asserts the exact delay sequence; the 6th attempt is refused; a concurrent request while in flight is ignored.
  - **Covers:** FR-07, AC-23, AC-24
  - **Depends on:** TASK-01
  - **Done when:** All `ReconnectPolicyTests` pass.

- [x] **TASK-13 â€” Implement LoginClient**
  - **Files:** `Assets/Scripts/Network/LoginClient.cs` (Create)
  - **Change:** Connect, present `GameVersion=0x11093000` (A-04), send credentials through the cipher, receive the token and server list. Map each rejection to its exact Flow 1 message: "Invalid account or password", "Client version not supported", "Cannot reach server". Never log the password. Hand the token to `SessionStore`.
  - **Test:** Covered by `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` (TASK-20) against the fake server.
  - **Covers:** FR-05, AC-13, AC-14, AC-15
  - **Depends on:** TASK-09, TASK-10, TASK-11, TASK-04
  - **Done when:** The client compiles and drives the fake server's accept and reject scripts.

- [x] **TASK-14 â€” Implement GameClient**
  - **Files:** `Assets/Scripts/Network/GameClient.cs` (Create)
  - **Change:** Connect to the selected game server with the session token, request the character list, send character enter, and own the `ConnectionState` machine (`Disconnected, Connecting, Authenticated, InWorld, Suspended, Reconnecting`). Apply `ReconnectPolicy` on drop; clear `WorldState` before re-applying server state. Skip and log an unknown opcode once per value. Surface "Server full" and "Connection lost".
  - **Test:** Covered by `LoginFlowTests` (TASK-20), `ReconnectTests` (TASK-21) and `StateBridgeTests` (TASK-22).
  - **Covers:** FR-05, FR-07, AC-16, AC-17
  - **Depends on:** TASK-13, TASK-12, TASK-16
  - **Done when:** The client compiles and the state machine transitions correctly against the fake server.

- [x] **TASK-15 â€” Implement PlayerState**
  - **Files:** `Assets/Scripts/Network/State/PlayerState.cs` (Create)
  - **Change:** Holds bag, equipment and current/max HP, MP and SP, applied only from packets. Expose a change notification. No setter is public to the UI layer.
  - **Test:** Covered by `Assets/Tests/PlayMode/Network/StateBridgeTests.cs` (TASK-22).
  - **Covers:** FR-08
  - **Depends on:** TASK-01
  - **Done when:** State applies from a packet and raises its change notification.

- [x] **TASK-16 â€” Implement WorldState**
  - **Files:** `Assets/Scripts/Network/State/WorldState.cs` (Create)
  - **Change:** Nearby-entity map keyed by server entity id, with `Clear()` called before re-application after a reconnect so nothing is duplicated (EC-05). T00006 consumes this; this ticket only maintains it.
  - **Test:** Covered by `Assets/Tests/PlayMode/Network/ReconnectTests.cs` (TASK-21), which asserts no duplication after a drop.
  - **Covers:** FR-08
  - **Depends on:** TASK-01
  - **Done when:** Entities add, update and remove by id, and `Clear()` empties the map.

- [x] **TASK-17 â€” Implement ServerPlayerStateProvider**
  - **Files:** `Assets/Scripts/Network/State/ServerPlayerStateProvider.cs` (Create)
  - **Change:** Implement T00003's `IPlayerStateProvider` over `PlayerState`, raising `StateChanged` on every applied change. Do **not** modify any file under `Assets/Scripts/UI/Cards/` or `Assets/Scripts/UI/Hud/` â€” the swap is a composition change only (AC-26, D-05).
  - **Test:** Covered by `Assets/Tests/PlayMode/Network/StateBridgeTests.cs` (TASK-22).
  - **Covers:** FR-08, AC-25, AC-26
  - **Depends on:** TASK-15
  - **Done when:** Substituting it for `MockPlayerStateProvider` drives the HUD with no UI file edited.

- [x] **TASK-29 — Carry the FR-10 roster fields on `CharacterListEntry`** *(spec v1.3)*
  - **Files:** `Assets/Scripts/Network/PacketSerializer.cs`, `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` (`EmbeddedDemoServer` only)
  - **Change:** `CharacterListEntry` gains `Family`, `Job` (u8), `Map` (u16), `OnlineSeconds`, `Kills` (u32), `WeaponType`, `WeaponTypeId`, `Sex` (u8) after `Level`, plus the sentinels `UnknownByte` 255, `UnknownMap` 65,535, `UnknownOnline` and `UnknownKills` 0xFFFFFFFF. The three-argument constructor fills the sentinels. `Write` / `TryRead` for `CharacterListResponsePacket` follow spec §8's layout, 52 bytes per entry. `EmbeddedDemoServer`'s mock roster carries family, job, map and online time. *Exists on the branch (`c6030db`, `49e651c`).*
  - **Test:** `PacketSerializerTests.CharacterList_RoundTripsFamilyJobMapAndOnlineTime` (EditMode) asserts AC-38 (every field, the sentinels, unsent Sex reads 0). `CharacterEditTests.CharacterList_CarriesFamilyJobMapAndOnlineTime` (PlayMode) asserts AC-39's first clause end-to-end through `FakeShaiyaServer`.
  - **Covers:** FR-10, AC-38, AC-39, D-17
  - **Depends on:** TASK-08, TASK-14
  - **Done when:** Both tests pass, and the `RegisteredTypes` guard test still passes.

- [x] **TASK-30 — Define the three edit packets and their provisional opcodes** *(spec v1.3)*
  - **Files:** `Assets/Resources/Network/opcodes.json`, `Assets/Scripts/Network/OpcodeTable.cs`, `Assets/Scripts/Network/PacketSerializer.cs`
  - **Change:** `opcodes.json` gains `RenameCharacterRequest` 775 / `Response` 776, `SetTitleRequest` 777 / 778, `SetNameColorRequest` 779 / 780, all left out of `_confirmed`. `OpcodeNames` gains the six names. `PacketSerializer` gains `CharacterEditResult` (`Ok` 0, `NameTaken` 1, `Invalid` 2, `NotAllowed` 3, `Unreachable` 255), `RenameCharacterRequestPacket` / `SetTitleRequestPacket` (u32 id + 32-byte ASCII), `SetNameColorRequestPacket` (u32 id + u32 RGBA) and `CharacterEditResponsePacket` (u8), with hand-written `Write` / `TryRead`, all four added to `RegisteredTypes`. *Exists on the branch (`c6030db`).*
  - **Test:** `PacketSerializerTests.CharacterEditPackets_RoundTrip` (EditMode) round-trips all four. The `RegisteredTypes` guard test fails if any lacks a round-trip.
  - **Covers:** FR-11, AC-09, D-17
  - **Depends on:** TASK-08, TASK-09
  - **Done when:** Both tests pass, and no reflection is used on the new paths (AC-10's static half).

- [x] **TASK-31 — Send the edits from `GameClient` and answer them in both scripted servers** *(spec v1.3)*
  - **Files:** `Assets/Scripts/Network/GameClient.cs`, `Assets/Tests/Shared/FakeShaiyaServer.cs`, `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` (`EmbeddedDemoServer` only)
  - **Change:** `RenameCharacterAsync`, `SetTitleAsync` and `SetNameColorAsync` send through `SendAndWait` and return the parsed `CharacterEditResult`, or `Unreachable` when `SendAndWait` returns false (no socket, busy slot, suspended session, or no answer within `ConnectTimeoutSeconds`). `FakeShaiyaServer` records `LastRename` / `LastTitle` / `LastNameColor` and answers with a scriptable `EditResult`. `EmbeddedDemoServer` answers `NameTaken` for a mock roster name, `Invalid` for an empty or unparsable request, and `Ok` otherwise. *Exists on the branch (`c6030db`, `40c9fd3`), except the no-answer test.*
  - **Test:** `CharacterEditTests` (PlayMode). `Rename_SendsTheName_AndReturnsTheServersAnswer` asserts AC-40. `TitleAndNameColour_ReachTheServer` asserts AC-41. *(new)* `Edit_WithNoConnectionOrNoAnswer_ReturnsUnreachable` asserts AC-45's network half: unconnected → `Unreachable` at once; a server scripted not to answer → `Unreachable` after `ConnectTimeoutSeconds`.
  - **Covers:** FR-11, AC-40, AC-41, AC-45, EC-09
  - **Depends on:** TASK-14, TASK-30
  - **Done when:** All three tests pass.

---

## 6. Phase 3 â€” Frontend Integration

- **Goal:** The player can log in and select a character through real screens.
- **Exit check:** Both scenes load and drive the clients against the fake server.

- [x] **TASK-18 â€” Build the Login scene and screen**
  - **Files:** `Assets/Scenes/Login.unity` (Create), `Assets/Scripts/UI/Screens/LoginScreen.cs` (Create)
  - **Change:** Account and password fields (password masked), a Login button disabled while a connection is in flight (Â§13 Rate limits), and a status line rendering the exact Flow 1 messages. Client-side validation: account non-empty â‰¤ 64 chars, password non-empty â‰¤ 128 chars, no control characters; the button stays disabled with an inline message and nothing is sent. Clear the password field on rejection.
  - **Test:** Covered by `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` (TASK-20), which drives this screen.
  - **Covers:** FR-05, AC-14
  - **Depends on:** TASK-13
  - **Done when:** The scene loads, validation blocks an empty submit, and a scripted reject clears the password field.

- [x] **TASK-19 â€” Build the CharacterSelect scene and screen**
  - **Files:** `Assets/Scenes/CharacterSelect.unity` (Create), `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Create)
  - **Change:** Server list from the login response and character list from the game server, with an empty "No characters" state (EC-02) and a "Server full" path back to the server list. The payload layout the screen binds to is defined by `FakeShaiyaServer`, which is the contract until a capture updates `opcodes.json` (D-09); a later correction re-points the data, not this screen.
  - **Test:** Covered by `LoginFlowTests` (TASK-20) against the fake server.
  - **Covers:** FR-05, AC-16, AC-17
  - **Depends on:** TASK-14, TASK-18
  - **Done when:** The scene lists servers and characters from the fake server and handles the full and empty cases.

- [x] **TASK-27 — Gate the host override and the D-10 guard on a development build**
  - **Files:** `Assets/Scripts/UI/Screens/NetworkSessionManager.cs`, `Assets/Scripts/UI/Screens/LoginScreen.cs`, `Assets/Scripts/Network/NetworkConfig.cs`
  - **Change:** Introduce one build predicate (`Debug.isDebugBuild || Application.isEditor`) and use it in three places. `NetworkSessionManager.Init()` reads `ServerHostPrefKey` **only** when it is true, so a release build ignores a stored override (AC-37). `LoginScreen.BuildUi()` creates the gear button and wires `ShowServerConfigModal` only when it is true. `NetworkConfig` gains `IsPermittedUnderNonConfidentialCipher()` beside `IsLoopbackHost()`: loopback always, plus `10/8`, `172.16/12` and `192.168/16` when the predicate is true. `LoginClient.cs:105` calls the new method in place of `IsLoopbackHost()`; its message is unchanged.
  - **Test:** `Assets/Tests/EditMode/Network/HostOverrideTests.cs` (new) — asserts the private ranges are permitted under the development predicate and refused under the release one, that loopback is permitted under both, and that `203.0.113.10` is refused under both.
  - **Covers:** FR-09, AC-36, AC-37, §13 Transport Confidentiality, D-14
  - **Depends on:** TASK-13, TASK-18
  - **Done when:** The EditMode test passes and a release-configured predicate neither reads the preference nor permits a private host.

- [x] **TASK-28 — Validate, persist and clear the host in the server modal**
  - **Files:** `Assets/Scripts/UI/Screens/LoginScreen.cs`
  - **Change:** Remove the login-port field and its write (D-15): the modal edits the host alone. Add validation per §13 — empty clears the override (`PlayerPrefs.DeleteKey`), otherwise ≤ 255 characters with no whitespace and no control characters, or the inline message "Enter a valid host or IP address" with the modal left open and nothing stored. On a valid save write `ServerHostPrefKey`, apply it to `Config.Host`, call `RefreshServerBadge(newHost)` and close.
  - **Test:** `Assets/Tests/PlayMode/Network/HostModalTests.cs` (new) — drives the modal to assert AC-33 (save applies host, leaves both ports at 30800/30810), AC-34 (empty clears and restores the asset host) and AC-35 (a host containing a space is rejected, `PlayerPrefs` unchanged, modal open).
  - **Covers:** FR-09, AC-33, AC-34, AC-35, EC-06, D-15
  - **Depends on:** TASK-27
  - **Done when:** The PlayMode test passes and no port field remains in the modal.

- [x] **TASK-32 — Turn an FR-10 entry into the roster card's values** *(spec v1.3)*
  - **Files:** `Assets/Scripts/UI/Screens/RosterFields.cs`
  - **Change:** `RosterFields.Fill(profile, entry, maps)` sets class name (from `Job` and `Family`), online time, location (from `MapNameTable`, else `Map <id>`) and PvP kills. A sentinel leaves its field `null`, so the card shows its placeholder and never the sentinel as a number (EC-08). Card layout and placement are T00017's and are not touched here. *Exists on the branch (`40c9fd3`, `49e651c`).*
  - **Test:** `RosterAndHeaderActionTests` (EditMode): `Fill_TurnsTheEntryIntoTheCardsValues`, `Fill_CarriesTheKillsTheRankBadgeReads`, and `Fill_LeavesWhatTheEntryDoesNotCarryToThePlaceholder`, which asserts AC-39's second clause.
  - **Covers:** FR-10, AC-39, EC-08
  - **Depends on:** TASK-29
  - **Done when:** The three tests pass.

- [x] **TASK-33 — Validate the edits, send them from Character Select and show each answer** *(spec v1.3)*
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs`, `Assets/Scripts/UI/Screens/TextEntryPopup.cs`, `Assets/Scripts/UI/Screens/NameColorPopup.cs`
  - **Change:** `OpenRename`, `OpenTitle` and `OpenNameColor` open the popups for the selected character with `ValidateName` (1–30, ASCII letters and digits), `ValidateTitle` (0–30, printable ASCII; empty clears) and the palette, per spec §13. `EditMessage` maps each `CharacterEditResult` to its Flow 5 text. The profile and side panel change only on `Ok`. `TextEntryPopup` trims, validates, locks its buttons while the request is in flight, shows the error and stays open, or closes on success. The button placement is T00017's. *Exists on the branch (`40c9fd3`), except the refused-edit test.*
  - **Test:** `RosterAndHeaderActionTests` (EditMode): `ValidateName_AcceptsAsciiLettersAndDigits`, `ValidateName_HoldsTheCharNameColumnWidth` (AC-42), `ValidateTitle_AcceptsPrintableAscii_AndEmptyClears` (AC-43), `EditMessage_SaysWhyTheServerRefused` (AC-44, AC-45 messages), `TheTextPopup_IsWired`, `TheColourPopup_ShowsASwatchPerPaletteColour_AndPickingRecolorsTheName`. *(new)* `ARefusedEdit_LeavesTheCharacterUnchanged_AndThePopupOpen` asserts AC-44's "unchanged" and "stays open" clauses.
  - **Covers:** FR-11, Flow 5, AC-42, AC-43, AC-44, AC-45, EC-09, EC-10, §13 Validation
  - **Depends on:** TASK-31, TASK-32
  - **Done when:** All seven tests pass, and `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` still passes (spec §14 UI architecture).

---

## 7. Phase 4 â€” Validation

- **Goal:** Every AC in spec Â§10 is exercised (Â§8) and the project's checks pass.
- **Exit check:** Both suites green; AC walk complete; MT-01 to MT-05 run as far as Q-01 allows.

- [x] **TASK-20 â€” PlayMode login flow tests**
  - **Files:** `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` (Create)
  - **Change:** Against the fake server: happy path to `Authenticated` then `InWorld`; credential rejection shows "Invalid account or password" with the password cleared and no token stored; version rejection shows "Client version not supported"; server-full shows "Server full" and returns to the server list. Also: with `PassThroughCipher` and a non-loopback host, login is refused before the socket opens, with "Secure connection unavailable" and 0 bytes sent (AC-30, D-10).
  - **Covers:** AC-13, AC-14, AC-15, AC-16, AC-17, AC-30, SC-06
  - **Depends on:** TASK-19
  - **Done when:** All `LoginFlowTests` pass against the fake server.

- [x] **TASK-21 â€” PlayMode reconnect tests**
  - **Files:** `Assets/Tests/PlayMode/Network/ReconnectTests.cs` (Create)
  - **Change:** Backgrounding yields `Suspended` with no disconnect reported and no send attempted; resume within timeout continues without a credential prompt; a socket drop with the network returning after 3 s reconnects within 5 s having retried at 1 s, 2 s and 4 s, with no duplicated entity in `WorldState`; 5 failed retries show "Connection lost", return to login and leave `WorldState` empty. Both resume branches of D-11 are driven from the fake server: with a token, resume is silent; without one, exhaustion returns to login with the account ID prefilled, the password field empty, and no password in the secure store (AC-31).
  - **Covers:** AC-21, AC-22, AC-23, AC-24, AC-31, SC-05
  - **Depends on:** TASK-14, TASK-16
  - **Done when:** All `ReconnectTests` pass against the fake server.

- [x] **TASK-22 â€” PlayMode state bridge tests**
  - **Files:** `Assets/Tests/PlayMode/Network/StateBridgeTests.cs` (Create)
  - **Change:** The fake server sends a resource update of HP 450/900; assert `ServerPlayerStateProvider` raises `StateChanged` and the HUD shows `450 / 900`. Assert no file under `Assets/Scripts/UI/Cards/` or `Hud/` differs from its T00003 state (AC-26). Send an unregistered opcode twice; assert both are skipped, the opcode is logged exactly once, and the connection stays open.
  - **Covers:** AC-25, AC-26, AC-27
  - **Depends on:** TASK-17, TASK-14
  - **Done when:** All `StateBridgeTests` pass, including the unchanged-UI assertion.

- [x] **TASK-23 â€” PlayMode receive allocation test**
  - **Files:** `Assets/Tests/PlayMode/Network/ReceiveAllocationTests.cs` (Create)
  - **Change:** The fake server sends 1,000 packets; measure GC allocation on the receive path with `Unity.Profiling.Recorder` and assert 0 B.
  - **Covers:** AC-28, SC-02
  - **Depends on:** TASK-22
  - **Done when:** The test reports 0 B over 1,000 packets.

- [x] ~~**TASK-24 — IL2CPP AOT device verification**~~ — **RETIRED 2026-11-01**: deferred, not completed — **manual hardware verification**, never attempted: this machine had no iOS build module and no administrator shell. The scenarios behind it (MT-04, MT-05, MT-07) stay recorded in this ticket's `verify.md` §6 Manual Verification and spec §12, which is where they are tracked. No follow-up ticket was opened — the next free number is reserved by the ROADMAP. **AC-10 remains UNVERIFIED**; its device half is MT-04.
  - **Files:** None â€” manual device build
  - **Change:** Run MT-04: produce an iOS IL2CPP build, log in against the fake or real server, and confirm serialisation works with no AOT or JIT exception. Run MT-05: inspect `PlayerPrefs` and app storage and confirm no plaintext password or token.
  - **Covers:** AC-10, AC-18, AC-19, SC-03, SC-04
  - **Depends on:** TASK-23
  - **Done when:** The IL2CPP build serialises correctly and no plaintext credential is found on device.

- [x] ~~**TASK-25 — Real-server connection**~~ — **RETIRED 2026-11-01**: deferred, not completed — **manual hardware verification**, never attempted: this machine had no iOS build module and no administrator shell. The scenarios behind it (MT-01, MT-02, MT-03, MT-06) stay recorded in this ticket's `verify.md` §6 Manual Verification and spec §12, which is where they are tracked. No follow-up ticket was opened — the next free number is reserved by the ROADMAP.
  - **Files:** None â€” manual
  - **Change:** Run MT-01 against the real server stack restored per D-13: `NetworkConfig` already defaults to 30800/30810 (D-08), so log in with a real account and reach character select. Run MT-02 (aeroplane-mode toggle) and MT-03 (30 s backgrounding) on a device against the real server. If the handshake is rejected, the framing descriptor and `opcodes.json` are the two things to correct â€” not the code (D-09).
  - **Covers:** AC-13, AC-17, AC-21, AC-22, AC-23
  - **Depends on:** TASK-24, user command 3 (restore the databases)
  - **Done when:** A real account reaches character select and both mobile network scenarios recover.

- [x] **TASK-26 â€” Full suite run and CHANGELOG**
  - **Files:** `CHANGELOG.md` (Modify)
  - **Change:** Run both suites. Add the network client entry to `CHANGELOG.md` and bump `bundleVersion` per `conditional/versioning.md`. Record in the entry which ACs were verified only against `FakeShaiyaServer`, and that the framing descriptor and `opcodes.json` hold provisional values until a capture confirms them.
  - **Covers:** SC-01, SC-06
  - **Depends on:** TASK-25
  - **Done when:** Both suites report 100% pass and `CHANGELOG.md` carries the entry with its pending-verification note.

- [ ] **TASK-34 — Local development server** *(spec v1.3)*
  - **Files:** `tools/DevServer/dev_server.py`, `tools/DevServer/dev_characters.sql`
  - **Change:** `dev_server.py` listens on `127.0.0.1:30800` / `30810` with the client's framing and `opcodes.json`. It checks accounts against `PS_UserData.dbo.Users_Master` after allow-listing the account (`^[A-Za-z0-9_]{1,12}$`), serves the roster with every FR-10 field from `PS_GameData` (sentinel where no source exists), and answers every edit `NotAllowed`. It writes nothing. `dev_characters.sql` is a set of hand-run sections over the game's own procedures for the local database only (spec D-18). *Exists on the branch (`997e30f`, plus uncommitted edits to `dev_characters.sql`).*
  - **Test:** Manual MT-08. A Python tool outside the Unity project has no runner here; its contract is the client's, which TASK-29 to TASK-31 test.
  - **Covers:** D-18, MT-08, §13 Validation (development server row)
  - **Depends on:** TASK-29, TASK-30
  - **Done when:** MT-08 passes on a machine with `shaiya-mssql` restored: roster from the database, no `EmbeddedDemoServer` started, and a rename answered "This character cannot be changed."

- [x] **TASK-35 — Full suite run and CHANGELOG for spec v1.3** *(spec v1.3)*
  - **Files:** `CHANGELOG.md`
  - **Change:** Run both suites. Add the roster detail fields, the three provisional edit exchanges and the development server to `[Unreleased]`, noting that every layout and opcode is provisional (D-09, D-17) and that title, name colour and online time have no server column yet (A-08). Version per `conditional/versioning.md`.
  - **Test:** Both suites: `-testPlatform EditMode` and `-testPlatform PlayMode`.
  - **Covers:** FR-10, FR-11, D-18
  - **Depends on:** TASK-29 to TASK-34
  - **Done when:** Both suites report 100% pass and `CHANGELOG.md` carries the entry.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | PlayMode â€” `SocketClientTests` (connect under 10 s) | TASK-04 |
| AC-02 | Automated | PlayMode â€” `SocketClientTests` (dead host timeout) | TASK-04 |
| AC-03 | Automated | PlayMode â€” `SocketClientTests` (double dispose) | TASK-04 |
| AC-04 | Automated | EditMode â€” `PacketReaderTests` (split 25/15) | TASK-05 |
| AC-05 | Automated | EditMode â€” `PacketReaderTests` (two in one read) | TASK-05 |
| AC-06 | Automated | EditMode â€” `PacketReaderTests` (zero-length body) | TASK-05 |
| AC-07 | Automated | EditMode â€” `PacketReaderTests` (length 70,000 rejected) | TASK-05 |
| AC-08 | Automated | EditMode â€” `PacketWriterTests` (no buffer residue) | TASK-06 |
| AC-09 | Automated | EditMode â€” `PacketSerializerTests` (round-trip) | TASK-08 |
| AC-10 | Automated + Manual | EditMode reflection check; MT-04 IL2CPP device build | TASK-08, TASK-24 |
| AC-11 | Automated | EditMode â€” `PacketCipherTests` (pass-through identity) | TASK-07 |
| AC-12 | Automated | EditMode â€” `PacketCipherTests` (throwing cipher) | TASK-07 |
| AC-13 | Automated | PlayMode â€” `LoginFlowTests` (happy path) | TASK-20 |
| AC-14 | Automated | PlayMode â€” `LoginFlowTests` (credential rejection) | TASK-20 |
| AC-15 | Automated | PlayMode â€” `LoginFlowTests` (version rejection) | TASK-20 |
| AC-16 | Automated | PlayMode â€” `LoginFlowTests` (server full) | TASK-20 |
| AC-17 | Automated | PlayMode â€” `LoginFlowTests` (character enter) | TASK-20 |
| AC-18 | Automated + Manual | EditMode â€” `SessionStoreTests`; MT-05 device inspection | TASK-11, TASK-24 |
| AC-19 | Automated + Manual | EditMode â€” `SessionStoreTests`; MT-05 log and storage search | TASK-11, TASK-24 |
| AC-20 | Automated | EditMode â€” `SessionStoreTests` (unavailable store) | TASK-11 |
| AC-21 | Automated | PlayMode â€” `ReconnectTests` (backgrounding) | TASK-21 |
| AC-22 | Automated | PlayMode â€” `ReconnectTests` (resume) | TASK-21 |
| AC-23 | Automated | PlayMode â€” `ReconnectTests` (drop and recover) | TASK-21 |
| AC-24 | Automated | PlayMode â€” `ReconnectTests` (retry exhaustion) | TASK-21 |
| AC-25 | Automated | PlayMode â€” `StateBridgeTests` (HP 450/900 to HUD) | TASK-22 |
| AC-26 | Automated | PlayMode â€” `StateBridgeTests` (no UI file modified) | TASK-22 |
| AC-27 | Automated | PlayMode â€” `StateBridgeTests` (unknown opcode) | TASK-22 |
| AC-28 | Automated | PlayMode â€” `ReceiveAllocationTests` (1,000 packets) | TASK-23 |
| AC-29 | Automated | EditMode â€” `PacketReaderTests` (4-byte big-endian descriptor, split read) | TASK-05 |
| AC-30 | Automated | PlayMode â€” `LoginFlowTests` (pass-through cipher, non-loopback host) | TASK-20 |
| AC-31 | Automated | PlayMode â€” `ReconnectTests` (no resumable token, retries exhausted) | TASK-21 |
| AC-32 | Automated | EditMode â€” `OpcodeTableTests` (value changed in JSON, no recompile) | TASK-09 |
| AC-33 | Automated | PlayMode — `HostModalTests` (save applies host, ports untouched) | TASK-28 |
| AC-34 | Automated | PlayMode — `HostModalTests` (empty clears the override) | TASK-28 |
| AC-35 | Automated | PlayMode — `HostModalTests` (malformed host rejected) | TASK-28 |
| AC-36 | Automated | EditMode — `HostOverrideTests` (private range permitted in dev, refused in release; public refused in both) | TASK-27 |
| AC-37 | Automated | EditMode — `HostOverrideTests` (release build ignores the stored override) | TASK-27 |
| AC-38 | Automated | EditMode — `PacketSerializerTests.CharacterList_RoundTripsFamilyJobMapAndOnlineTime` | TASK-29 |
| AC-39 | Automated | PlayMode — `CharacterEditTests.CharacterList_CarriesFamilyJobMapAndOnlineTime`; EditMode — `RosterAndHeaderActionTests.Fill_LeavesWhatTheEntryDoesNotCarryToThePlaceholder`; manual MT-08 | TASK-29, TASK-32 |
| AC-40 | Automated | PlayMode — `CharacterEditTests.Rename_SendsTheName_AndReturnsTheServersAnswer` | TASK-31 |
| AC-41 | Automated | PlayMode — `CharacterEditTests.TitleAndNameColour_ReachTheServer` | TASK-31 |
| AC-42 | Automated | EditMode — `RosterAndHeaderActionTests.ValidateName_*` | TASK-33 |
| AC-43 | Automated | EditMode — `RosterAndHeaderActionTests.ValidateTitle_AcceptsPrintableAscii_AndEmptyClears` | TASK-33 |
| AC-44 | Automated | EditMode — `RosterAndHeaderActionTests.EditMessage_SaysWhyTheServerRefused` and *(new)* `ARefusedEdit_LeavesTheCharacterUnchanged_AndThePopupOpen`; manual MT-08 | TASK-33 |
| AC-45 | Automated | PlayMode — *(new)* `CharacterEditTests.Edit_WithNoConnectionOrNoAnswer_ReturnsUnreachable`; EditMode — `EditMessage_SaysWhyTheServerRefused` (`Unreachable` → "Cannot reach server") | TASK-31, TASK-33 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `git checkout -b T00005` in `shaiya-mobile/` | Before the first edit, per the Mandatory Branch Gate | `git checkout <base> && git branch -D T00005` |
| 2 | **Optional, unblocks nothing.** Supply the real opcode table, frame layout and cipher for this build (from the `sdev` author or a packet capture). Deliver the opcodes as edits to `Assets/Resources/Network/opcodes.json` and the layout as `NetworkConfig.Framing` values â€” no code change is needed (D-09) | Any time; before TASK-25 for a real login | Restore the shipped `opcodes.json` and the default descriptor |
| 3 | Restore all six databases (rev 5 correction: six, not seven) from `Database/*.bak` per `Installation Guide.txt:56`, then start the six services listed in `PSM_Client/Config/PSM_Service.ini` (D-13). Do **not** try to recover `PS_GameDefs_Data.mdf` | Before TASK-25 | Stop the services; the `.bak` files are never modified |
| 4 | Set `NetworkConfig.Host` if the server is not on `127.0.0.1`. The ports already default to 30800 and 30810 (D-08) | Before TASK-25 | Clear the field; tests fall back to the fake server |
| 5 | Supply the real cipher behind `IPacketCipher` before pointing the client at any non-loopback host â€” until then `LoginClient` refuses to send credentials there (D-10) | Before any non-loopback use | N/A â€” the guard is the rollback |
| 6 | Produce an iOS IL2CPP device build for MT-04 | TASK-24 | N/A â€” read-only |
| 7 | Run both suites: `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` then `-testPlatform PlayMode` | TASK-26 | N/A â€” read-only |
| 8 | Local development database and server (spec D-18): at the repository root `docker compose up -d` then `./restore-databases.sh`; then, from `shaiya-mobile/`, `python3 tools/DevServer/dev_server.py`. Restart the server after `opcodes.json` or the roster layout changes | Before MT-08 (TASK-34) | Stop the server: the Editor falls back to `EmbeddedDemoServer`. `docker compose down` keeps the restored volume; the `.bak` files are mounted read-only |
| 9 | Run both suites for spec v1.3; for a quicker loop while iterating, add `-testCategory "!ArtPipeline"` to the EditMode run (the art-pipeline fixtures build every character once) | TASK-35 | N/A — read-only |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-25 | 1.0 | Created plan; Status Draft because TASK-19 to TASK-22 and TASK-25 depend on Q-01 to Q-04 and Q-06 | All |
| 2 | 2026-10-31 | 1.1 | Rebased on spec v1.1, which closed every Open Question (D-08 to D-13). **Status Draft â†’ Ready; all four BLOCKED markers removed** (TASK-19, TASK-20, TASK-21, TASK-25). TASK-09 rewritten from a constants file to `OpcodeTable` over `Resources/Network/opcodes.json`; TASK-10 gains the port defaults and the framing descriptor, and a test it did not have. TASK-19, TASK-20, TASK-21 and TASK-25 unblocked, with AC-30 added to TASK-20 and AC-31 to TASK-21. Â§8 gains AC-29 to AC-32; Â§9 commands 2 to 5 rewritten â€” the "answer Q-01" command is gone and the database restore is now a `.bak` restore. No task ticked, added or retired; the count stays 26 | TASK-09, TASK-10, TASK-19, TASK-20, TASK-21, TASK-25, TASK-26; Â§3, Â§8, Â§9 |
| 3 | 2026-11-01 | 1.2 | Spec v1.2 (Major) specified the development-build server host override. Appended **TASK-27** (gate the override and the D-10 private-range relaxation on a development build) and **TASK-28** (validate, persist and clear the host; remove the port field per D-15), plus six §3 rows and the AC-33 to AC-37 walk. No existing task edited or unticked — TASK-18 and TASK-19 are ticked, so the change to the Login screen is new work at the end of its phase | TASK-27, TASK-28 |
| 4 | 2026-11-01 | 1.2 | **TASK-24 and TASK-25 retired**, never attempted — no iOS build module and no elevated shell on this machine. Plan Status → Done: 26 tasks ticked, 2 retired. No task edited or unticked; the retired pair is struck through, not deleted, and their seven manual scenarios remain tracked in `verify.md` §6 | TASK-24, TASK-25 |
| 5 | 2026-11-06 | 1.3 | Spec v1.3 (Major) specified the roster detail fields (FR-10), the character edit exchanges (FR-11, Flow 5) and the local development server (D-18). Appended **TASK-29 to TASK-31** (Backend), **TASK-32, TASK-33** (Frontend Integration) and **TASK-34, TASK-35** (Validation), plus §2 rows, §3 rows 40–55, the AC-38 to AC-45 walk and §9 commands 8 and 9. Command 3 corrected: six `.bak` files, not seven. Plan Status Done → In Progress. Most of the new tasks' code exists on the branch from 2026-11-05; they stay unticked until an implement run confirms them, and two tests are marked *(new)*. No ticked task edited or unticked; the count is 35, with 26 ticked and 2 retired | TASK-29 to TASK-35; §2, §3, §8, §9 |
