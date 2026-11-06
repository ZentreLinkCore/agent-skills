# Feature Specification — Authoritative Network Client & Packet Bridge

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00005 |
| Feature Name | Authoritative Network Client & Packet Bridge |
| Created Date | 2026-10-25 |
| Specification Version | 1.3 |
| Status | In Review |

---

## 1. Overview

- **What is being built:** An asynchronous TCP socket client that connects the Unity mobile client to the existing Shaiya login and game servers, with framed packet I/O, a pluggable cipher, secure credential storage, mobile-aware reconnection, and an authoritative state layer the UI consumes.
- **Problem it solves:** The client currently has no way to reach the server, so every dynamic value — inventory, equipment, gold, HP/MP/SP, entity positions — is mock data.
- **Why this feature exists:** Server authority is the architectural rule for this project; this ticket is where the client stops simulating and starts obeying the server.

> **Scope boundary (D-01).** The wire format of this server build — listening ports, packet framing, opcode numbering and the cipher — is not derivable from anything in the repository and is not invented here. This spec defines the **client architecture** with testable contracts against a scripted fake server, and gates the concrete wire values behind Q-01 to Q-04. Tasks that need those values are marked BLOCKED in `plan.md` and are the only ones that cannot start.

---

## 2. Objective

### Main Goals

1. Provide an asynchronous, zero-allocation-on-receive TCP client usable from Unity's main thread.
2. Frame, serialise and deserialise packets in an AOT-safe way that survives iOS IL2CPP.
3. Authenticate through the login server, obtain the game server list, and reach character select.
4. Store credentials and the session token in the platform secure store, never in plain preferences.
5. Survive mobile network reality: backgrounding, Wi-Fi/cellular handover and socket drops.
6. Expose authoritative player and world state to T00003's UI and T00006's entity layer.

### Expected Outcome

A player launches the app, enters credentials, and reaches character select against a real Shaiya server; the HUD and cards show live server values instead of mock data. Backgrounding the app and switching networks reconnects without duplicating state or re-prompting for credentials.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Packet framing is correct under adverse stream conditions | 100% of split, coalesced and zero-length cases parsed correctly | `Assets/Tests/EditMode/Network/PacketReaderTests.cs` |
| SC-02 | Receive loop allocates nothing per packet | 0 B GC alloc over 1,000 received packets | `Assets/Tests/PlayMode/Network/ReceiveAllocationTests.cs` |
| SC-03 | Serialisation is AOT-safe | 0 reflection or dynamic-emit calls on the serialisation path | `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` + IL2CPP device build |
| SC-04 | Credentials never reach plain storage | 0 occurrences of the password or token in `PlayerPrefs` or any plaintext file | `Assets/Tests/EditMode/Network/SessionStoreTests.cs` |
| SC-05 | Reconnection restores a usable session | Reconnect within 5 s of network restoration, with no duplicated entities | `Assets/Tests/PlayMode/Network/ReconnectTests.cs` |
| SC-06 | Login flow reaches character select against the fake server | 100% of the scripted handshake sequence completes | `Assets/Tests/PlayMode/Network/LoginFlowTests.cs` |

---

## 3. Background and Motivation

- **Current limitation:** No network code exists in the repository, and T00003 binds to `MockPlayerStateProvider` rather than a real feed.
- **Business or technical reason:** The ROADMAP assigns the packet bridge to T00005 as the milestone that makes the client authoritative.
- **Why this solution is needed:** `conditional/mobile-game.md` §2.C forbids the client from reaching the database directly, so packets are the only legitimate source of dynamic state; and the server stack (`ps_login.exe`, `ps_session.exe`, `ps_game.exe` with `sdev` hooks) already exists and will not be changed to accommodate the client.

---

## 4. Scope

### Included

- `AsyncSocketClient` — asynchronous connect, send and receive with a reusable buffer.
- `PacketReader` / `PacketWriter` — length-prefixed framing over a stream.
- `PacketSerializer` — hand-written, AOT-safe struct ↔ bytes mapping.
- `IPacketCipher` with a pass-through implementation and the real cipher behind Q-03.
- `OpcodeTable` — opcode names and values loaded from a data asset, not compiled constants (D-09).
- `LoginClient` — handshake, authentication, server list.
- `GameClient` — character select and in-game packet exchange.
- `MainThreadDispatcher` — marshals socket-thread callbacks onto Unity's main thread.
- `SessionStore` — credentials and token in the platform secure store.
- `NetworkConfig` — host, ports (D-08) and the wire framing descriptor (D-09).
- `PlayerState` / `WorldState` — authoritative state applied from packets.
- `ServerPlayerStateProvider` — implements T00003's `IPlayerStateProvider` from `PlayerState`.
- A scripted fake server for tests.
- **Server host override, development builds only (D-14, D-15):** a gear button and "SERVER CONNECTION" modal on the Login screen that sets `NetworkConfig.Host` for the session and persists it, so a phone can reach a development PC. Absent from release builds.
- **Roster detail fields (FR-10, D-17):** each character list entry carries Family, Job, Map, online time, kills, the equipped weapon and Sex after Level. Provisional, like every layout here (D-09).
- **Character edit exchanges (FR-11, Flow 5, D-17):** rename, set title and set name colour, sent from Character Select with one shared answer, the client-side validation in front of them and the message for each answer. Provisional; `FakeShaiyaServer` and the Editor's `EmbeddedDemoServer` answer them.
- **Local development server (D-18):** `tools/DevServer/dev_server.py`, a development-only stand-in for `ps_login` / `ps_game` that serves the restored database's accounts and characters read-only.

### Not Included

- Changing anything server-side — `ps_*.exe`, `sdev*.dll` and `Bin/Config/` are read-only; the client adapts to them.
- Reverse-engineering the protocol as a deliverable — the architecture is built against the fake server. The ports are now known (D-08); the framing widths and opcode values are still unobserved and arrive as **data**, not as a spec change (D-09).
- Item Mall purchase transactions — deferred to a follow-up once the item and currency opcodes are known.
- Combat packet handling, entity spawn and movement sync — deferred to T00006, which consumes `WorldState`.
- Chat, party, guild, trade and mail — no ROADMAP milestone covers them.
- A gateway or proxy between client and server — the client connects directly (D-12). Revisited only if MT-04 shows a mobile carrier network breaks the direct path.
- Account registration and password reset — out of the client's scope.
- A host or port editor in a **release** build — the override is development-only (D-14). A release build takes host and ports from the `NetworkConfig` asset and shows no gear button.
- Player-editable **ports** — the modal edits the host only (D-15). `LoginPort` and `GamePort` stay in `NetworkConfig` at D-08's 30800 / 30810.
- The parts of the 2026-11-04 editor-first UI brief (`refactor-implementation.md`) that have no counterpart in these screens — a toast notification, a 3D Character Select environment with lighting and character spawn points, server selection hosted in the Login scene, and a Remember Me that persists the account — are new behavior for their own specification. D-16 covers only the restructuring of what already existed.
- Where the edit buttons, the roster cards and their pages, and the dais model sit and how they look are owned by T00017 (Character Select redesign). This ticket owns the wire exchanges behind them, the validation in front of them, and the messages they produce (FR-10, FR-11, Flow 5).
- A server-side source for the title, the name colour or the total online time. `PS_GameData.dbo.Chars` has no column for any of them (A-08), and the server is not modified (first bullet).

---

## 5. User Flow

### Flow 1 — Log in and reach character select (Player)

**Entry point:** The login screen on app launch.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Enters account name and password, taps Login | `LoginClient` connects to the configured login host and port and performs the handshake, presenting the protocol version | Connection established; a "Connecting" state is shown |
| 2 | Waits | The client sends the authentication packet with credentials encrypted by `IPacketCipher` | Server accepts; a session token is returned |
| 3 | Waits | `SessionStore` writes the token to the platform secure store; the server list is received | Server list appears |
| 4 | Selects a server | `GameClient` connects to that game server and requests the character list | Character select screen shows the account's characters |
| 5 | Selects a character | `GameClient` sends the character-enter request | The world scene loads with authoritative state applied |

**Failure paths:**

- Step 1, when the host is unreachable or the connect times out after 10 s: the client reports "Cannot reach server" and returns to the login form → credentials are retained in the form, the password is not logged.
- Step 2, when the server rejects the credentials: the client reports "Invalid account or password" → no token is stored and the password field is cleared.
- Step 2, when the server rejects the protocol version: the client reports "Client version not supported" → the player is not left on a blank screen.
- Step 3, when the secure store is unavailable: the session continues in memory only and a warning is logged → the token is never written to plain preferences as a fallback.
- Step 4, when the game server is full (`MaxConnection` reached): the client reports "Server full" → the player returns to the server list.
- Any step, when the socket drops: Flow 3 applies.

### Flow 2 — Play with authoritative state (Player)

**Entry point:** The world scene, after character enter.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Plays | `GameClient` receives state packets and applies them to `PlayerState` and `WorldState` | `ServerPlayerStateProvider` raises `StateChanged`; the HUD and cards show live values |
| 2 | Opens the inventory card | The card reads bag contents from `PlayerState`, not from a mock | Real inventory is shown |

**Failure paths:**

- Step 1, when an unknown opcode arrives: the packet is skipped, its opcode is logged once per opcode, and the connection is kept → an unrecognised packet never kills the session.
- Step 1, when a packet's declared length exceeds the maximum frame size: the connection is closed with a protocol error → the client does not attempt to allocate an attacker-chosen buffer size.

### Flow 3 — Survive a mobile network event (Player)

**Entry point:** An active session when the app is backgrounded, the network changes, or the socket drops.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Backgrounds the app | The client marks the session suspended and stops sending | No spurious disconnect is reported to the player |
| 2 | Returns to the app within the server's timeout | The client resumes on the existing socket if alive, otherwise reconnects using the stored token | Play resumes without re-entering credentials |
| 3 | Moves from Wi-Fi to cellular | The socket drops; the client detects it and reconnects with backoff (1 s, 2 s, 4 s, 8 s, capped at 5 attempts) | Reconnected within 5 s of network availability |

**Failure paths:**

- Step 2, when the stored token has expired: the client returns to the login screen with "Session expired" → it does not loop silently.
- Step 3, when all 5 attempts fail: the client reports "Connection lost" and returns to the login screen → `WorldState` is cleared so no stale entity survives into the next session.
- Step 3, when reconnection succeeds: `WorldState` is reset before the server's state is re-applied → no entity is duplicated.

### Flow 4 — Point the client at a development server (Developer / tester, **development builds only**)

**Entry point:** the gear button beside the server badge on the Login screen. The button, the modal and the stored
override exist only in a build compiled with `DEVELOPMENT_BUILD || UNITY_EDITOR` (D-14); a release build has none of them.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps the gear beside the server badge | The "SERVER CONNECTION" modal opens over a dimmed backdrop, with the host field prefilled from the active `NetworkConfig.Host` | The current host is visible before anything is changed |
| 2 | Types a host or IP address | The field accepts it; nothing is applied yet | The entry is editable and cancellable |
| 3 | Taps SAVE & CONNECT | The value is validated (§13 Validation), written to `PlayerPrefs` under `NetworkSessionManager.ServerHostPrefKey`, and applied to the active `NetworkConfig.Host`; the modal closes | The server badge shows the new host, and the next login attempt uses it |
| 4 | Relaunches the app | `NetworkSessionManager.Init()` reads the stored host and overrides the asset's value | The chosen host survives a restart |
| 5 | Clears the field and saves | The stored override is removed | The client returns to the `NetworkConfig` asset's host |

**Failure paths:**

- Step 3, when the host is empty, longer than 255 characters, or contains a control character or whitespace: the modal
  reports "Enter a valid host or IP address", nothing is stored, and the modal stays open.
- Step 3, when the host is outside loopback and the private ranges and no confidential cipher is active: the value is
  stored, but the next login is refused by the D-10 guard with "Secure connection unavailable" — see FR-09 and AC-36.
- Any step, in a **release** build: the gear button does not exist, and a host left in `PlayerPrefs` by an earlier
  development build is ignored (D-14).

### Flow 5 — Edit the selected character (Player)

**Entry point:** Character Select with a character selected. The Change Name, Title and Name Color buttons sit in the side panel header, placed by T00017.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps **Change Name** | `CharacterSelectScreen.OpenRename` opens `TextEntryPopup` titled "CHANGE NAME", prefilled with the current name and limited to 30 characters | The popup is open |
| 2 | Enters a name and confirms | The trimmed text is checked by `ValidateName`; when valid, `GameClient.RenameCharacterAsync(id, name)` sends `RenameCharacterRequest` and the popup locks its buttons until the answer | Nothing else can be sent while the request is in flight |
| 3 | Waits | The server answers `Ok` | The popup closes and the side panel header shows the new name |
| 4 | Taps **Title**, enters a title (or clears it) and confirms | `ValidateTitle`, then `SetTitleAsync(id, title)`; an empty title clears it | On `Ok` the popup closes and the header shows the title, or none |
| 5 | Taps **Name Color**, picks a colour | `NameColorPopup` sends `SetNameColorAsync(id, 0xRRGGBBAA)` | On `Ok` the popup closes and the name is drawn in that colour |

**Failure paths:**

- Step 2 or 4, when the text fails validation: the popup shows "Enter a name." / "Use at most 30 characters." / "Use letters and digits only." (name) or "Use at most 30 characters." / "Use letters, digits and spaces only." (title) → nothing is sent and the popup stays open.
- Step 3, when the server answers `NameTaken`, `Invalid` or `NotAllowed`: the popup shows "That name is already taken.", "The server refused that value." or "This character cannot be changed." → the popup stays open and the character is unchanged.
- Step 3, when there is no game connection, another exchange is in flight, or no answer arrives within `NetworkConfig.ConnectTimeoutSeconds`: the result is `Unreachable` and the popup shows "Cannot reach server" → the character is unchanged.

---

## 6. Functional Requirements

### FR-01 — Asynchronous socket client

- **Requirement ID:** FR-01
- **Description:** The system must provide a non-blocking TCP client that never stalls the Unity main thread.
- **Expected Behavior:** `AsyncSocketClient.ConnectAsync(host, port, timeout)` completes or fails within the timeout (default 10 s). Send and receive use a pre-allocated buffer and allocate nothing per operation. All callbacks reach consumers through `MainThreadDispatcher`. `Dispose` closes the socket and releases the buffer exactly once.
- **Verified by:** AC-01, AC-02, AC-03

### FR-02 — Packet framing

- **Requirement ID:** FR-02
- **Description:** The system must correctly frame packets from a byte stream under all stream conditions.
- **Expected Behavior:** `PacketReader` reassembles a packet split across reads, separates two packets arriving in one read, and handles a zero-length body. A declared length above `MaxFrameSize` (65,535 bytes) closes the connection with a protocol error rather than allocating. `PacketWriter` encodes field widths and endianness consistently and reuses its buffer with no cross-packet bleed. The frame layout is read from `NetworkConfig.Framing` — length width, endianness, whether the length counts the header, and opcode width — so a wrong guess at the real layout is a configuration change, never a rewrite (D-09). The shipped default is A-03’s layout.
- **Verified by:** AC-04, AC-05, AC-06, AC-07, AC-08, AC-29

### FR-03 — AOT-safe serialisation

- **Requirement ID:** FR-03
- **Description:** The system must serialise packets without reflection or runtime code generation so iOS IL2CPP builds work.
- **Expected Behavior:** Each packet type has a hand-written read and write method. The serialisation path calls no `System.Reflection` API and emits no dynamic code. Every registered packet type round-trips to identical bytes.
- **Verified by:** AC-09, AC-10

### FR-04 — Pluggable cipher

- **Requirement ID:** FR-04
- **Description:** The system must isolate the handshake cipher behind an interface so the real algorithm can be supplied without touching the socket or framing layers.
- **Expected Behavior:** `IPacketCipher` exposes `Encrypt(Span<byte>)` and `Decrypt(Span<byte>)`. `PassThroughCipher` implements it as a no-op for tests. The cipher is applied between framing and serialisation. A payload that fails to decrypt is dropped and logged without closing the connection.
- **Verified by:** AC-11, AC-12

### FR-05 — Login and character select flow

- **Requirement ID:** FR-05
- **Description:** The system must authenticate through the login server and reach character select on a game server.
- **Expected Behavior:** `LoginClient` connects, presents the protocol version, sends credentials, receives a session token and the server list. `GameClient` connects to the chosen server, requests the character list, and sends the character-enter request. Each documented rejection (bad credentials, unsupported version, server full) surfaces its exact message from Flow 1 and leaves the client in a usable state. Opcode values come from `OpcodeTable`, loaded from a data asset at startup; adding or correcting an opcode requires no recompile and no spec change (D-09).
- **Verified by:** AC-13, AC-14, AC-15, AC-16, AC-17, AC-32

### FR-06 — Secure credential and session storage

- **Requirement ID:** FR-06
- **Description:** The system must keep credentials and the session token out of plaintext storage.
- **Expected Behavior:** `SessionStore` writes the token to the Android Keystore or iOS Keychain. It never writes the password anywhere. `PlayerPrefs` and plaintext files contain no password or token at any point. Logout clears the stored token. When the secure store is unavailable, the session is held in memory only and a warning is logged — there is no plaintext fallback. Credentials are never transmitted under `PassThroughCipher` to a host that is not loopback: the attempt is refused before any byte is sent, with "Secure connection unavailable" (D-10).
- **Verified by:** AC-18, AC-19, AC-20, AC-30

### FR-07 — Mobile-aware reconnection

- **Requirement ID:** FR-07
- **Description:** The system must recover from backgrounding, network handover and socket drops.
- **Expected Behavior:** On backgrounding the session is marked suspended with no disconnect reported. On resume the client reuses a live socket or reconnects with the stored token. A dropped socket triggers backoff retries at 1 s, 2 s, 4 s and 8 s, capped at 5 attempts; success reconnects within 5 s of network availability. `WorldState` is cleared before re-applying server state so nothing is duplicated. Exhausted retries return the player to login with "Connection lost" and a cleared `WorldState`. Resume is capability-detected (D-11): if the login response carried a resumable token the client resumes silently; if it did not, reconnection returns to the login screen with the account ID prefilled and the password field empty. The password is never cached in either case.
- **Verified by:** AC-21, AC-22, AC-23, AC-24, AC-31

### FR-08 — Authoritative state exposure

- **Requirement ID:** FR-08
- **Description:** The system must expose server state to the UI through T00003's existing interface.
- **Expected Behavior:** `PlayerState` holds bag, equipment and current/max HP, MP and SP as applied from packets. `WorldState` holds nearby entities. `ServerPlayerStateProvider` implements `IPlayerStateProvider` over `PlayerState` and raises `StateChanged` on every applied change. No UI file changes: substituting this provider for `MockPlayerStateProvider` is the only integration step. An unknown opcode is skipped and logged once per opcode without closing the connection.
- **Verified by:** AC-25, AC-26, AC-27

### FR-09 — Development server host override

- **Requirement ID:** FR-09
- **Description:** In development builds only, the player must be able to point the client at a server host other than
  the one shipped in `NetworkConfig`, without editing a file or rebuilding.
- **Expected Behavior:** The Login screen shows a gear button and a "SERVER CONNECTION" modal when the build is
  compiled with `DEVELOPMENT_BUILD || UNITY_EDITOR`; in any other build neither exists and no stored override is read (D-14). The
  modal edits the **host only**; `LoginPort` and `GamePort` remain `NetworkConfig`'s (D-15, D-08). A saved host is
  validated per §13, persisted in `PlayerPrefs` under `NetworkSessionManager.ServerHostPrefKey`, applied to the active
  config, and reflected in the server badge. An empty value clears the override and restores the asset's host. The
  default host is never assigned in source: `NetworkConfig` remains the only place it is written (D-04).
  In a development build the D-10 guard additionally accepts the private ranges `10/8`, `172.16/12` and `192.168/16`
  as it accepts loopback; in a release build D-10 is unchanged and absolute.
- **Verified by:** AC-33, AC-34, AC-35, AC-36, AC-37

### FR-10 — Roster detail fields

- **Requirement ID:** FR-10
- **Description:** Each character list entry must carry what Character Select shows per character beyond the name and level.
- **Expected Behavior:** `CharacterListEntry` carries, after `Level` and in this order: `Family` (u8, `Chars.Family`: 0 Human, 1 Elf, 2 Vail, 3 Deatheater), `Job` (u8, `Chars.Job` 0–5), `Map` (u16, `Chars.Map`), `OnlineSeconds` (u32), `Kills` (u32, `Chars.K1`), `WeaponType` and `WeaponTypeId` (u8 each, the item in `CharItems` Bag 0 Slot 5; type 0 when none is equipped) and `Sex` (u8, `Chars.Sex`: 0 male, 1 female). A field with no source is sent as its sentinel: `Family` / `Job` 255, `Map` 65,535, `OnlineSeconds` / `Kills` 0xFFFFFFFF. The client treats a sentinel as "not known" and never displays it as a value. The layout is provisional under D-09 and changes by editing `PacketSerializer` and `opcodes.json` once a capture exists (D-17).
- **Verified by:** AC-38, AC-39

### FR-11 — Character edit exchanges

- **Requirement ID:** FR-11
- **Description:** The player must be able to rename the selected character, set or clear its title, and set its name colour.
- **Expected Behavior:** `GameClient` exposes `RenameCharacterAsync(uint id, string newName)`, `SetTitleAsync(uint id, string title)` and `SetNameColorAsync(uint id, uint rgba)`. Each sends its request and awaits one `CharacterEditResult` (`Ok` 0, `NameTaken` 1, `Invalid` 2, `NotAllowed` 3) through the single-exchange `SendAndWait` (code-review v1 #2). No connection, a busy exchange slot, a suspended session or no answer within `ConnectTimeoutSeconds` returns the client-only value `Unreachable` (255), which is never read from the wire. `CharacterSelectScreen` validates before sending (§13 Validation), shows each result's exact Flow 5 message, and changes the displayed character only on `Ok`. The server decides: a valid-looking name may still be refused.
- **Verified by:** AC-40, AC-41, AC-42, AC-43, AC-44, AC-45

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Credentials and tokens never reach plaintext storage or logs; every inbound packet is treated as untrusted; details in §13 | 0 plaintext occurrences; 0 unbounded allocations from a declared length |
| NFR-02 | Performance | The receive path allocates nothing per packet and never blocks the main thread | 0 B GC alloc over 1,000 packets; main-thread block < 1 ms per frame |
| NFR-03 | Scalability | Framing holds under the game server's connection and traffic profile | Correct parsing at `MaxConnection` 1,000 server-side; frames up to 65,535 bytes |
| NFR-04 | Maintainability | Protocol details are isolated so wire changes touch one layer | Opcodes in one file; cipher behind `IPacketCipher`; ports in `NetworkConfig` |
| NFR-05 | Reliability | No single malformed or unknown packet ends the session | Unknown opcode skipped and logged; only an oversize frame or a decrypt-storm closes the connection |

---

## 8. Technical Design

### Architecture

- **Where it fits:** The Unity client at `shaiya-mobile/`, layer `Network`, feeding `UI` (T00003) and later `Combat`/`Entities` (T00006).
- **Pattern followed:** Layered socket client — transport, framing, cipher, serialisation, protocol clients, state — per `conditional/mobile-game.md` §1 and §2.C. Reference: `Assets/Scripts/UI/State/IPlayerStateProvider.cs` (T00003), the interface this ticket implements for real.

| Component | Status | Path |
| --- | --- | --- |
| `Network.asmdef` | New | `Assets/Scripts/Network/Network.asmdef` |
| `AsyncSocketClient` | New | `Assets/Scripts/Network/AsyncSocketClient.cs` |
| `PacketReader` | New | `Assets/Scripts/Network/PacketReader.cs` |
| `PacketWriter` | New | `Assets/Scripts/Network/PacketWriter.cs` |
| `PacketSerializer` | New | `Assets/Scripts/Network/PacketSerializer.cs` |
| `IPacketCipher` / `PassThroughCipher` | New | `Assets/Scripts/Network/IPacketCipher.cs` |
| `OpcodeTable` | New | `Assets/Scripts/Network/OpcodeTable.cs` (loads `Assets/Resources/Network/opcodes.json`) |
| `LoginClient` | New | `Assets/Scripts/Network/LoginClient.cs` |
| `GameClient` | New | `Assets/Scripts/Network/GameClient.cs` |
| `MainThreadDispatcher` | New | `Assets/Scripts/Network/MainThreadDispatcher.cs` |
| `SessionStore` | New | `Assets/Scripts/Network/SessionStore.cs` |
| `NetworkConfig` | New | `Assets/Scripts/Network/NetworkConfig.cs` |
| `PlayerState` | New | `Assets/Scripts/Network/State/PlayerState.cs` |
| `WorldState` | New | `Assets/Scripts/Network/State/WorldState.cs` |
| `ServerPlayerStateProvider` | New | `Assets/Scripts/Network/State/ServerPlayerStateProvider.cs` |
| `IPlayerStateProvider` | Reused | `Assets/Scripts/UI/State/IPlayerStateProvider.cs` (T00003) |
| `FakeShaiyaServer` | New | `Assets/Tests/Shared/FakeShaiyaServer.cs` |
| `CharacterListEntry` roster fields (FR-10) | Extended (v1.3) | `Assets/Scripts/Network/PacketSerializer.cs` |
| `CharacterEditResult` and the three edit packets (FR-11) | New (v1.3) | `Assets/Scripts/Network/PacketSerializer.cs`; opcodes in `Assets/Resources/Network/opcodes.json` |
| `EmbeddedDemoServer` | Extended (v1.3) | Inside `Assets/Scripts/UI/Screens/NetworkSessionManager.cs`, `#if UNITY_EDITOR` only: mock roster with detail fields; answers the three edits (`NameTaken` for a mock name) |
| Local development server | New (v1.3, development only) | `tools/DevServer/dev_server.py`, `tools/DevServer/dev_characters.sql` (D-18) |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `Login` scene | `Assets/Scenes/Login.unity` | New | Account and password entry, connection status. Holds the `ScreenCanvas` prefab, an `EventSystem` and the `LoginScreen` prefab (D-16) |
| `CharacterSelect` scene | `Assets/Scenes/CharacterSelect.unity` | New | Server list and character list. Holds the `ScreenCanvas` prefab, an `EventSystem`, the cathedral atmosphere layer and the `CharacterSelectionUI` prefab (D-16) |
| `LoginScreen` | `Assets/Scripts/UI/Screens/LoginScreen.cs` on `Assets/Prefabs/UI/Login/LoginScreen.prefab` | New | Binds the authored login form to `LoginClient`; in development builds opens `ServerConfigPopup` (FR-09); hands over to Character Select through `LoadingOverlay` |
| `ServerConfigPopup` | `Assets/Scripts/UI/Screens/ServerConfigPopup.cs` on `Assets/Prefabs/UI/Login/ServerConfigPopup.prefab` (variant of `Common/Popup.prefab`) | New | The FR-09 "SERVER CONNECTION" modal: validates, persists and clears the host override |
| `CharacterSelectScreen` | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` on `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` | New | Binds the server and character lists to `GameClient`; validates and sends the three character edits and shows their results (FR-11, Flow 5); spawns one server row per server and one `CharacterSlot` per character, nothing else |
| Server selection | `Assets/Prefabs/UI/Login/ServerSelection.prefab`, `ServerRowView.cs` | New | Server card, scrolling list, the row template the screen clones, ENTER |
| Character selection | `CharacterSelectionView.cs`; `CharacterSlot.prefab` + `CharacterSlotView.cs`; `CharacterSidePanel.prefab` + `CharacterSidePanelView.cs`; `CharacterActions.prefab` + `CharacterActionsView.cs`; `TextEntryPopup.prefab` + `TextEntryPopup.cs`; `NameColorPopup.prefab` + `NameColorPopup.cs`; `EmptyRosterPopup.prefab`; `RosterFields.cs`, `MapNameTable.cs`; `CharacterDaisPreview.cs` (prefabs in `Assets/Prefabs/UI/CharacterSelect/`) | New | Roster column and its pages, the selected character's side panel with the three edit buttons, the action row, the dais preview, the two edit popups, the no-characters popup. `RosterFields.Fill` turns an FR-10 entry into the card's values, and a sentinel into a placeholder. Layout, paging and the dais are specified by T00017; the edit exchanges, validation and messages by FR-11. `CharacterInformation.prefab` was removed on 2026-11-05 (commit `40c9fd3`) |
| Shared screen parts | `Assets/Prefabs/UI/Common/{ScreenCanvas,GlassCard,Popup,LoadingOverlay}.prefab`; `PopupController.cs`, `ScreenTransition.cs`, `PlateButton.cs`; sprites in `Assets/UI/Screens/` | New | 1920 × 1080 / match 0.5 canvas with backdrop and `SafeArea`; the one glass card; the popup base; the scene-change bridge; idle / active plate buttons; the screens' panel art as sprite assets |
| `StatusHud` | `Assets/Prefabs/UI/Hud/StatusHud.prefab` | Reused | Displays live resources; unchanged by this ticket |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `ConnectionState` | `GameClient` | enum `Disconnected, Connecting, Authenticated, InWorld, Suspended, Reconnecting` | Every transport or protocol transition |
| `PlayerState` | `Assets/Scripts/Network/State/PlayerState.cs` | bag, equipment, HP/MP/SP current and max | A state packet is applied |
| `WorldState` | `Assets/Scripts/Network/State/WorldState.cs` | nearby entity map keyed by server entity id | An entity packet is applied; cleared on reconnect |
| `SessionToken` | Platform secure store via `SessionStore` | opaque `string` | Login success; cleared on logout or expiry |
| `ServerHostOverride` | `PlayerPrefs`, key `NetworkSessionManager.ServerHostPrefKey` (`"Shaiya_ServerHost"`) | `string`; empty means "use the `NetworkConfig` asset" | Saved from the development host modal; read once in `NetworkSessionManager.Init()`. Not a secret and never read in a release build (D-14) |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Tap Login | TCP `login_host:login_port` (port per Q-01) | "Connecting" with the button disabled | Server list screen | "Cannot reach server" / "Invalid account or password" / "Client version not supported"; form restored, password cleared on rejection |
| Select server | TCP `game_host:game_port` (port per Q-01) | "Entering" spinner | Character select screen | "Server full"; returns to the server list |
| Select character | Character-enter packet (opcode per Q-02) | "Loading world" | World scene with authoritative state | "Connection lost"; returns to login with `WorldState` cleared |
| Confirm Change Name | `RenameCharacterRequest` → `RenameCharacterResponse` (FR-11) | Popup buttons locked | Popup closes; header shows the new name | Flow 5 message; popup stays open |
| Confirm Title | `SetTitleRequest` → `SetTitleResponse` (FR-11) | Popup buttons locked | Popup closes; header shows the title, or none when cleared | Flow 5 message; popup stays open |
| Pick a name colour | `SetNameColorRequest` → `SetNameColorResponse` (FR-11) | Popup buttons locked | Popup closes; the name is recoloured | Flow 5 message; popup stays open |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| TCP | `ps_login.exe` listener, port **30800** (D-08) | N/A — binary protocol, not HTTP | `LoginClient` | Unauthenticated until credentials are accepted |
| TCP | `ps_game.exe` listener, port **30810** (D-08) | N/A — binary protocol, not HTTP | `GameClient` | Authenticated session token required |
| — | `ps_session.exe` | Not a client endpoint | — | Server-to-server only (D-08) |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| N/A — no server-side class is written; `ps_login.exe`, `ps_session.exe` and `ps_game.exe` are existing binaries this ticket does not modify | N/A | N/A | N/A |

**Request / response contract** — the login handshake, expressed as a field layout rather than JSON, because the transport is binary.

```jsonc
// Frame layout (FR-02) — the one wire contract this ticket fixes
{
  "length":  "uint16, little-endian, total frame size including this field",
  "opcode":  "uint16, little-endian",            // widths from NetworkConfig.Framing; values from OpcodeTable (D-09)
  "payload": "length - 4 bytes, cipher-applied"  // cipher per Q-03
}
```

```jsonc
// Login success (payload, after decryption) — field names fixed, wire widths from NetworkConfig.Framing (D-09)
{ "sessionToken": "opaque string", "serverList": [{ "id": 0, "name": "Core", "load": 0 }] }
```

```jsonc
// Login rejection (payload, after decryption)
{ "reason": "InvalidCredentials | UnsupportedVersion | ServerFull" }
```

```jsonc
// CharacterListResponse (FR-10) — PROVISIONAL layout (D-09, D-17); 52 bytes per entry
{
  "count": "u8, capped at MaxListEntries (64)",
  "entries": [{
    "id": "u32", "name": "fixed ASCII, 32 bytes", "level": "u8",
    "family": "u8 (255 = not sent)", "job": "u8 (255 = not sent)", "map": "u16 (65535 = not sent)",
    "onlineSeconds": "u32 (0xFFFFFFFF = not sent)", "kills": "u32 (0xFFFFFFFF = not sent)",
    "weaponType": "u8 (0 = none)", "weaponTypeId": "u8", "sex": "u8 (0 male, 1 female)"
  }]
}
```

```jsonc
// Character edits (FR-11) — PROVISIONAL opcodes 775–780 in opcodes.json (D-09, D-17)
{ "RenameCharacterRequest":  { "characterId": "u32", "newName": "fixed ASCII, 32 bytes" } }   // 775 → 776
{ "SetTitleRequest":         { "characterId": "u32", "title":   "fixed ASCII, 32 bytes; empty clears" } } // 777 → 778
{ "SetNameColorRequest":     { "characterId": "u32", "rgba":    "u32, 0xRRGGBBAA" } }          // 779 → 780
// Each response (776, 778, 780):
{ "result": "u8 — Ok 0 | NameTaken 1 | Invalid 2 | NotAllowed 3" }   // Unreachable 255 is client-only, never on the wire
```

**Processing logic**

1. `AsyncSocketClient` connects and reads into a pre-allocated buffer.
2. `PacketReader` reassembles frames, rejecting any declared length above `MaxFrameSize`.
3. `IPacketCipher.Decrypt` is applied to the payload; a failure drops that packet and logs it.
4. `PacketSerializer` maps the payload to a packet struct via its hand-written reader.
5. `LoginClient` or `GameClient` handles the packet, or skips and logs an unknown opcode once.
6. Handlers apply changes to `PlayerState` / `WorldState` and raise `StateChanged` through `MainThreadDispatcher`.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| N/A — the client never connects to MSSQL (`conditional/mobile-game.md` §2.C). `PS_UserData`, `PS_GameDefs` and `PS_GameData` are read by the server only | N/A | N/A |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| N/A — no table is created, read or changed by the client | N/A | N/A | N/A | N/A | N/A |

**Relationships:** N/A — no client-side database work. Static definitions come from `gamedefs.db` (T00001), dynamic state from packets.

**Server-side sources of the FR-10 fields (read by the server, never by the client):** `PS_GameData.dbo.Chars.Family`, `.Job`, `.Map`, `.K1`, `.Sex`, and `CharItems` Bag 0 Slot 5 for the weapon. No column holds a total online time, a title or a name colour (A-08). The development server (D-18) reads these from the restored database in its own process; nothing in the client assembly connects to MSSQL.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| N/A — no database work in this ticket | N/A | N/A |

**Data backfill / seed:** N/A — no database work. `FakeShaiyaServer` supplies scripted packet sequences for tests. `tools/DevServer/dev_characters.sql` holds hand-run queries that create, re-equip, change and delete test characters through the game's own stored procedures, for the **local** development database only (D-18).

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| `ps_login.exe` | Account authentication and server list | TCP, binary framed | Account name and password, cipher-applied | Connect 10 s; no retry on rejection | "Cannot reach server" or the exact rejection message |
| `ps_session.exe` | Brokers the game server list (`GameServerCount=1`, `Game01=Core`) | TCP, reached via the login server | Server-side only | Inherited from the login connection | Empty server list surfaces as "Cannot reach server" |
| `ps_game.exe` | Character list, character enter, character edits (FR-11), in-world state | TCP, binary framed | Session token from login | Connect 10 s; reconnect backoff 1/2/4/8 s, 5 attempts; an edit waits `ConnectTimeoutSeconds` | "Server full", "Connection lost", or a Flow 5 message |
| `tools/DevServer/dev_server.py` (**development only**, D-18) | Stands in for `ps_login` / `ps_game` on `127.0.0.1:30800` / `30810` with the provisional protocol; serves the local database's accounts and characters read-only | TCP, the same framing and `opcodes.json`; pass-through cipher | Account and password checked against the local `PS_UserData` | — | Not running: the Editor falls back to `EmbeddedDemoServer`; every character edit is answered `NotAllowed` |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | A fake server accepting connections | `ConnectAsync("127.0.0.1", port, 10s)` is called | The task completes connected in under 10 s and the main thread is never blocked more than 1 ms in a frame |
| AC-02 | FR-01 | A host that does not accept connections | `ConnectAsync` is called with a 10 s timeout | The task faults after 10 s with a timeout, and the UI shows "Cannot reach server" |
| AC-03 | FR-01 | A connected client | `Dispose()` is called twice | The socket closes once, the buffer is released once, and no exception is thrown |
| AC-04 | FR-02 | A 40-byte packet delivered as two reads of 25 and 15 bytes | The reader processes both reads | Exactly one packet is produced with the correct 36-byte payload |
| AC-05 | FR-02 | Two complete packets arriving in a single read | The reader processes that read | Exactly two packets are produced in order |
| AC-06 | FR-02 | A frame declaring length 4 (header only, zero-length body) | The reader processes it | One packet is produced with a zero-length payload and no exception |
| AC-07 | FR-02 | A frame declaring length 70,000 (above `MaxFrameSize` 65,535) | The reader processes it | The connection closes with a protocol error and no buffer of that size is allocated |
| AC-08 | FR-02 | A writer that has sent a 100-byte packet | A 20-byte packet is written next | The second frame is exactly 20 bytes with no residue from the first |
| AC-09 | FR-03 | Each registered packet type with representative values | It is written then read back | The resulting struct equals the original and the bytes round-trip identically |
| AC-10 | FR-03 | The serialisation path | It is analysed statically and run in an IL2CPP build | No `System.Reflection` call and no dynamic emit occur, and the IL2CPP build serialises correctly |
| AC-11 | FR-04 | `PassThroughCipher` | A payload is encrypted then decrypted | The output equals the input byte for byte |
| AC-12 | FR-04 | A cipher that throws on a corrupted payload | A corrupted packet arrives | The packet is dropped and logged, and the connection stays open |
| AC-13 | FR-05 | A fake server scripted to accept credentials | The login flow runs | A session token is received, the server list is populated, and the state is `Authenticated` |
| AC-14 | FR-05 | A fake server scripted to reject credentials | The login flow runs | The UI shows "Invalid account or password", no token is stored, and the password field is cleared |
| AC-15 | FR-05 | A fake server scripted to reject the protocol version | The login flow runs | The UI shows "Client version not supported" and the client returns to the login form |
| AC-16 | FR-05 | A fake server scripted to report the game server full | A server is selected | The UI shows "Server full" and returns to the server list |
| AC-17 | FR-05 | An authenticated session | A character is selected | The character-enter request is sent and the state becomes `InWorld` |
| AC-18 | FR-06 | A successful login | The token is stored | The token is present in the platform secure store and absent from `PlayerPrefs` and every plaintext file |
| AC-19 | FR-06 | A successful login | All logs and stored files are searched for the password | The password appears nowhere — not in storage, not in any log line |
| AC-20 | FR-06 | A device where the secure store is unavailable | Login succeeds | The session is held in memory, a warning is logged, and nothing is written to `PlayerPrefs` |
| AC-21 | FR-07 | An active in-world session | The app is backgrounded | The state becomes `Suspended`, no disconnect is reported to the player, and no send is attempted |
| AC-22 | FR-07 | A suspended session within the server timeout | The app returns to the foreground | Play resumes without re-entering credentials |
| AC-23 | FR-07 | An in-world session whose socket drops | The network returns after 3 s | The client reconnects within 5 s, having retried at 1 s, 2 s and 4 s, and `WorldState` holds no duplicated entity |
| AC-24 | FR-07 | An in-world session whose socket drops permanently | All 5 retries fail | The UI shows "Connection lost", the client returns to login, and `WorldState` is empty |
| AC-25 | FR-08 | An in-world session | The server sends a resource update of HP 450/900 | `ServerPlayerStateProvider` raises `StateChanged` and the HUD shows `450 / 900` |
| AC-26 | FR-08 | T00003's cards bound to `IPlayerStateProvider` | `ServerPlayerStateProvider` replaces `MockPlayerStateProvider` | No file under `Assets/Scripts/UI/Cards/` or `Hud/` is modified, and the cards show live data |
| AC-27 | FR-08 | An in-world session | A packet with an unregistered opcode arrives twice | Both are skipped, the opcode is logged exactly once, and the connection stays open |
| AC-28 | NFR-02 | An in-world session | 1,000 packets are received | GC allocation attributable to the receive path is 0 B |
| AC-29 | FR-02 | `NetworkConfig.Framing` set to a 4-byte big-endian length with the length excluding the header | A frame in that layout arrives split across two reads | `PacketReader` reassembles it correctly, and no file under `Assets/Scripts/Network/` is edited to make it work |
| AC-30 | FR-06 | `PassThroughCipher` active and `NetworkConfig.Host` set to `203.0.113.10` | Login is attempted with a password | `LoginClient` refuses before opening the socket, surfaces "Secure connection unavailable", and 0 bytes are sent |
| AC-31 | FR-07 | A login response that carried **no** resumable token, then a dropped socket | All retries are exhausted | The client returns to login with the account ID prefilled, the password field empty, and nothing readable as a password in the secure store |
| AC-32 | FR-05 | `opcodes.json` with `LoginRequest` changed from `0x0101` to `0x0201` | The client is restarted without recompiling | `LoginClient` sends opcode `0x0201`, and the assembly timestamp is unchanged |
| AC-33 | FR-09 | A development build on the Login screen, `NetworkConfig.Host` = `127.0.0.1` | The gear is tapped, `192.168.1.20` is entered, and SAVE & CONNECT is tapped | The modal closes, the badge reads `Server: 192.168.1.20`, `PlayerPrefs.GetString("Shaiya_ServerHost")` returns `192.168.1.20`, and the active `NetworkConfig.Host` is `192.168.1.20` while `LoginPort` is still `30800` and `GamePort` still `30810` |
| AC-34 | FR-09 | A development build with a stored override of `192.168.1.20` | The modal is opened, the host field is cleared, and SAVE & CONNECT is tapped | The stored key is removed and the active host returns to the `NetworkConfig` asset's value |
| AC-35 | FR-09 | A development build with the modal open | `19 2.168.1.20` (containing a space) is entered and saved | "Enter a valid host or IP address" is shown, the modal stays open, and `PlayerPrefs` is unchanged |
| AC-36 | FR-09 | A **development** build, `PassThroughCipher` active, host set to `192.168.1.20` (private range) | Login is attempted | The D-10 guard permits it and the socket opens; with the host set to `203.0.113.10` (public) the same attempt is refused with "Secure connection unavailable" and 0 bytes are sent |
| AC-37 | FR-09 | A **release** build (compiled without `DEVELOPMENT_BUILD` or `UNITY_EDITOR`) with `Shaiya_ServerHost` = `192.168.1.20` already in `PlayerPrefs` | The app starts and the Login screen is shown | No gear button exists, the stored value is not read, `NetworkConfig.Host` is the asset's value, and AC-30's refusal still applies to any non-loopback host |
| AC-38 | FR-10 | A `CharacterListResponsePacket` holding entry (7, "Hero", 80, family 2, job 3, map 30, onlineSeconds 673200, kills 12288, weaponType 2, weaponTypeId 138, sex 1) and entry (8, "Nova", 12) built with only id, name and level | It is written then read back | The first entry reads back with exactly those values; the second reads Family 255, Job 255, Map 65535, OnlineSeconds 0xFFFFFFFF, Kills 0xFFFFFFFF, weapon type 0 and Sex 0; each entry occupies 52 bytes after the 1-byte count |
| AC-39 | FR-10 | `FakeShaiyaServer.Characters` = one entry with family 2, job 3, map 30, onlineSeconds 673200 | `GameClient.RequestCharacterListAsync()` completes | The returned entry has Family 2, Job 3, Map 30 and OnlineSeconds 673200; an entry whose Map is 65535 gives the card no location value (placeholder shown, not "Map 65535") |
| AC-40 | FR-11 | A connected `GameClient` and `FakeShaiyaServer.EditResult` = `Ok` | `RenameCharacterAsync(7, "Nova")` is awaited | It returns `Ok` and the server's `LastRename` is `"Nova"`; with `EditResult` = `NameTaken` the same call returns `NameTaken` |
| AC-41 | FR-11 | A connected `GameClient` and `EditResult` = `Ok` | `SetTitleAsync(7, "The Slayer")` then `SetNameColorAsync(7, 0xFF0000FF)` are awaited | Both return `Ok`; the server's `LastTitle` is `"The Slayer"` and `LastNameColor` is `0xFF0000FF` |
| AC-42 | FR-11 | The Change Name popup | `""`, a 31-character name, `"Vae lor"` and `"Vælor"` are each confirmed | The popup shows "Enter a name.", "Use at most 30 characters.", "Use letters and digits only." and "Use letters and digits only." respectively, stays open, and nothing is sent |
| AC-43 | FR-11 | The Title popup | `""`, a 31-character title and `"The\tSlayer"` (a tab inside; the popup trims only the ends) are each confirmed | `""` is sent (clears the title); the 31-character title shows "Use at most 30 characters." and the tab one "Use letters, digits and spaces only.", and neither is sent |
| AC-44 | FR-11 | An edit popup and a server answering `Invalid`, then `NotAllowed` | The edit is confirmed each time | The popup shows "The server refused that value." then "This character cannot be changed.", stays open, and the displayed character is unchanged |
| AC-45 | FR-11 | An edit popup with no game connection, or a server that never answers | The edit is confirmed | Within `ConnectTimeoutSeconds` the result is `Unreachable`, the popup shows "Cannot reach server", and the displayed character is unchanged |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | A frame declares a length above `MaxFrameSize`, or a payload fails to decrypt | Oversize frame closes the connection with a protocol error and allocates nothing; a decrypt failure drops that packet only | AC-07, AC-12 |
| EC-02 | Empty data | The server list is empty, or the account has no characters | "Cannot reach server" for an empty server list; an empty character list shows a "No characters" state, not a blank screen | AC-13, AC-17 |
| EC-03 | Permission | Credentials are rejected, or the session token has expired on resume | "Invalid account or password" with the password cleared; an expired token returns to login with "Session expired" rather than looping | AC-14, AC-22 |
| EC-04 | Failure | The host is unreachable, the connect times out, or the game server is full | "Cannot reach server" after 10 s; "Server full" returns to the server list; neither leaves the UI stuck in a loading state | AC-02, AC-16 |
| EC-05 | Unexpected behavior | Reconnect fires while a previous reconnect is in flight, or state is re-applied after a drop | Only one reconnect runs at a time; `WorldState` is cleared before re-application so no entity is duplicated | AC-23, AC-24 |
| EC-06 | Invalid input | The host modal is saved with an empty, over-long, or malformed value | An empty value **clears** the override and restores the asset's host; a value over 255 characters, or containing whitespace or a control character, is rejected inline with "Enter a valid host or IP address" and nothing is stored | AC-34, AC-35 |
| EC-07 | Permission | A host override left in `PlayerPrefs` by a development build is present when a release build starts | The release build ignores it entirely and uses the `NetworkConfig` asset (D-14); the stored value is neither read nor deleted | AC-37 |
| EC-08 | Empty data | A roster entry the server has no source for (no online total, no kills, unknown map) | The field is sent as its sentinel and the card shows its placeholder, never the sentinel as a number | AC-38, AC-39 |
| EC-09 | Unexpected behavior | An edit is confirmed twice quickly, or while another exchange is in flight | The popup locks its buttons while one request is in flight; a second `SendAndWait` is refused and returns `Unreachable` instead of orphaning the first | AC-45 |
| EC-10 | Permission | The server refuses an edit (`NameTaken`, `Invalid`, `NotAllowed`), including the development server, which answers every edit `NotAllowed` (D-18) | The exact Flow 5 message; nothing about the character changes on screen | AC-40, AC-44 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `PacketReader.Feed` | Split across reads; two in one read; zero-length body; oversize declared length; a byte-at-a-time drip feed | AC-04, AC-05, AC-06, AC-07 |
| `PacketWriter.Write` | Field widths and endianness; buffer reuse with no bleed; maximum-size frame | AC-08 |
| `PacketSerializer` | Round-trip each registered type; no reflection on the path | AC-09, AC-10 |
| `PassThroughCipher` | Encrypt then decrypt is identity; a throwing cipher drops one packet only | AC-11, AC-12 |
| `SessionStore` | Token written to the secure store; password never persisted; logout clears; unavailable store falls back to memory, never to `PlayerPrefs` | AC-18, AC-19, AC-20 |
| `ReconnectPolicy` | Backoff sequence 1, 2, 4, 8 s capped at 5 attempts; a second reconnect request while one is in flight is ignored | AC-23, AC-24 |
| `NetworkConfig.IsPermittedUnderNonConfidentialCipher` | Loopback permitted in both build modes; `10/8`, `172.16/12`, `192.168/16` permitted only under the development predicate; a public address refused in both; a release build ignores a stored host override | AC-36, AC-37 |
| `PacketSerializer` roster and edit packets | Roster entry with every FR-10 field and one with sentinels round-trips; the three edit requests and the response round-trip; `RegisteredTypes` guard covers the four new types | AC-09, AC-38 |
| `RosterFields.Fill` | A sentinel gives a placeholder, never a value; kills reach the rank badge | AC-39, EC-08 |
| `CharacterSelectScreen.ValidateName` / `ValidateTitle` / `EditMessage` | Each Flow 5 validation message; empty title accepted; each `CharacterEditResult` maps to its exact message | AC-42, AC-43, AC-44, AC-45 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Login happy path | `FakeShaiyaServer` scripted to accept | Token received, server list populated, state `Authenticated`, then `InWorld` after character select | AC-13, AC-17 |
| Login rejections | Fake server scripted to reject credentials, version, and report full | Each exact message surfaces and the client stays usable | AC-14, AC-15, AC-16 |
| Reconnect | Fake server drops the socket, returns after 3 s | Reconnect within 5 s; no duplicated entity in `WorldState` | AC-23 |
| Reconnect exhaustion | Fake server never returns | "Connection lost", back to login, `WorldState` empty | AC-24 |
| Backgrounding | Simulated pause and resume | `Suspended` then resumed with no credential prompt | AC-21, AC-22 |
| State to UI | Fake server sends HP 450/900 | HUD shows `450 / 900`; no UI file modified | AC-25, AC-26 |
| Unknown opcode | Fake server sends an unregistered opcode twice | Both skipped, logged once, connection open | AC-27 |
| Receive allocation | Fake server sends 1,000 packets | 0 B GC alloc on the receive path | AC-28 |
| Host modal (development build) | Login screen with the modal open | A saved host applies and persists with both ports untouched; an empty value clears the override; a host containing whitespace is rejected inline with `PlayerPrefs` unchanged | AC-33, AC-34, AC-35 |
| Roster detail fields | `FakeShaiyaServer.Characters` with detail fields | `RequestCharacterListAsync` returns them unchanged | AC-39 |
| Character edits | `FakeShaiyaServer.EditResult` scripted per case | Each request reaches the server with its exact value; each scripted answer comes back; no answer gives `Unreachable` | AC-40, AC-41, AC-45 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | A restored `PS_UserData`/`PS_GameData` and a running server stack with known ports (Q-01) | Log in from a device with a real account | Reaches character select against the real server | AC-13, AC-17 |
| MT-02 | An in-world session on a phone | Toggle aeroplane mode on for 3 s, then off | Reconnects within 5 s; no duplicated characters on screen | AC-23 |
| MT-03 | An in-world session on a phone | Background the app for 30 s, then resume | Play resumes without re-entering credentials | AC-21, AC-22 |
| MT-04 | An iOS IL2CPP device build | Log in and play briefly | Serialisation works; no AOT or JIT exception | AC-10 |
| MT-05 | A device with a successful login | Inspect `PlayerPrefs` and app storage with a file browser | No password or token in plaintext; the only key present is the non-secret `Shaiya_ServerHost` | AC-18, AC-19 |
| MT-06 | A **development** build on a phone and a development PC on the same LAN | Open the gear, enter the PC's private address, save, then log in | The badge updates, the login is **not** refused by the D-10 guard, and character select is reached | AC-33, AC-36 |
| MT-07 | A **release** build on a phone whose `PlayerPrefs` already holds `Shaiya_ServerHost` | Launch and inspect the Login screen | No gear button is shown and the client uses the `NetworkConfig` asset's host | AC-37 |
| MT-08 | The local database restored in `shaiya-mssql` (D-13) and `python3 tools/DevServer/dev_server.py` running from `shaiya-mobile/` | Log in from the Editor with a local account, open the roster, then try Change Name | The roster shows the database's characters with their class, map, kills, weapon and sex; no `EmbeddedDemoServer` starts; the rename shows "This character cannot be changed." | AC-39, AC-44, D-18 |

**Test command:** Unity Test Runner — `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` and `-testPlatform PlayMode`.

---

## 13. Security Considerations

### Authentication

- Account name and password are sent to `ps_login.exe` over the binary protocol, cipher-applied by `IPacketCipher`. The server is the sole authority on credential validity; the client performs no local authentication and caches no password.
- Session continuity uses the server-issued token held in the platform secure store, never a re-sent password.
- An unauthenticated client cannot reach `ps_game.exe`: the character list and character-enter requests require the session token.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Unauthenticated client | Connect to the login server; submit credentials once per attempt | Game-server requests without a valid token are rejected by the server; the client surfaces "Session expired" and returns to login |
| Authenticated player | Request the character list, enter a character they own, receive state for their session | The server rejects a character the account does not own; the client surfaces the rejection and returns to character select |
| Authenticated player, editing (FR-11) | Rename, set the title and set the name colour of a character the roster listed | The server answers `NotAllowed` (or `Invalid` / `NameTaken`); the client shows the Flow 5 message and changes nothing on screen |
| Any client | N/A — no client-side privilege exists. Every authorization decision is the server's; the client renders the outcome | Server rejection is displayed, never bypassed or retried silently |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| Frame `length` | `4 ≤ length ≤ 65,535` (`MaxFrameSize`) | Connection closed with a protocol error; no allocation of the declared size |
| Frame `opcode` | Must be a registered opcode | Packet skipped, opcode logged once per distinct value, connection kept |
| Decrypted payload | Must decrypt and match the packet type's declared field layout | Packet dropped and logged; connection kept |
| Account name (client-side) | Non-empty, ≤ 64 characters, no control characters | Login button disabled with an inline message; nothing is sent |
| Password (client-side) | Non-empty, ≤ 128 characters | Login button disabled with an inline message; nothing is sent |
| Server list entry | `id` within the received list; `name` non-empty | A malformed entry is skipped; the remaining servers are shown |
| Server host (development modal, FR-09) | Either empty (clears the override) or: ≤ 255 characters, no whitespace, no control characters | "Enter a valid host or IP address" inline; the modal stays open and `PlayerPrefs` is not written |
| New name (client-side, FR-11) | Trimmed; 1–30 characters (`NameMaxLength`); ASCII letters and digits only, because the wire string is fixed-width ASCII | "Enter a name." / "Use at most 30 characters." / "Use letters and digits only."; nothing is sent |
| Title (client-side, FR-11) | Trimmed; 0–30 characters (`TitleMaxLength`; empty clears); printable ASCII 32–126 only | "Use at most 30 characters." / "Use letters, digits and spaces only."; nothing is sent |
| Name colour (FR-11) | One of `NameColorPopup`'s palette swatches, sent as `0xRRGGBBAA` | No free-form input exists |
| Roster entry (inbound, FR-10) | Read field by field to the declared layout; `count` capped at 64; a short payload fails the whole read | A failed read is treated like any malformed packet (row 3); sentinels are shown as placeholders |
| Development server input (D-18) | Every value placed in a SQL statement is allow-listed first: account `^[A-Za-z0-9_]{1,12}$`, ids as integers | Unknown or malformed account: login rejected; no query runs |

### Transport Confidentiality

- The real handshake cipher is unknown (D-10 supersedes Q-03). Until it is supplied, `PassThroughCipher` sends cleartext, so **credentials may not leave the device over it to a non-loopback host.** `LoginClient` checks `NetworkConfig.Host` against the loopback range before the socket is opened and refuses otherwise, with "Secure connection unavailable" (AC-30).
- This is a guard, not encryption. It keeps a development default from becoming a production password leak; it does not make the pass-through path safe.

**Build-dependent scope of the guard (D-14).** The rule above is the **release** rule and is absolute: in a release
build the only permitted hosts under a non-confidential cipher are loopback, and there is no way for a player to
change the host. In a **development** build (compiled with `DEVELOPMENT_BUILD || UNITY_EDITOR`) the guard additionally accepts the
RFC 1918 private ranges `10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16`, because the whole purpose of FR-09 is to
let a test device reach a development PC on the same LAN. A public address is refused in **every** build. This widens
the guard only where no real user's password exists, and the widening is compiled out of the shipped binary rather
than being a runtime flag someone can set.

### Data Protection

- **Sensitive fields:** Account name, password, session token. The account name may be remembered at the player's choice; the password and token are never written to plain storage.
- **Exposure rules:** The password is never logged, never written to disk, and never included in a packet dump. Packet logging, if enabled for debugging, redacts the authentication packet's payload entirely. The session token is written only to the Android Keystore or iOS Keychain; when that store is unavailable the session stays in memory and no plaintext fallback is used.
- **Write protection:** The client applies state only from server packets; it never pushes authoritative values. There is no client-side write path to any database.

### API Security

- **Object access (IDOR):** Character ids and entity ids arrive from the server and are echoed back only on explicit player action. The server validates ownership of a selected character; the client does not assume an id it was not sent is valid, and never enumerates ids. The three edit requests carry only the id of the character currently selected from the received roster.
- **Mass assignment:** Each packet type has a hand-written reader that populates only its declared fields (FR-03), so an oversized or extended payload cannot set unintended state.
- **Rate limits:** Login attempts are limited client-side to one in-flight attempt at a time with the button disabled while connecting, and reconnection is bounded to 5 attempts with exponential backoff (FR-07). Server-side rate limiting is the server's responsibility and is not modified by this ticket.
- **Untrusted input:** Every inbound byte is untrusted. The two concrete defences are the `MaxFrameSize` bound (AC-07), which prevents an attacker-chosen allocation, and the registered-opcode check (AC-27), which prevents dispatch to an unintended handler.

---

## 14. Implementation Notes

- **Conventions to follow:** `conditional/mobile-game.md` §1, §2.B (Prefab-First), §2.C, §2.D, §2.E; `core/security-baseline.md`; `conditional/realtime.md`; `conditional/code-quality.md`.
- **UI architecture (D-16):** the Login and Character Select layout is authored in the Editor, as the prefabs §8 Frontend lists, and the prefab is the only source of truth. A screen script binds `[SerializeField]` references, holds state and talks to the clients; it never constructs a control, draws a sprite, or creates a canvas or an `EventSystem`. The only things instantiated at runtime are authored prefabs: a server row per server, a `CharacterSlot` per character, and `LoadingOverlay` per scene change. No authored sprite, rect or object is overwritten or replaced at runtime, except state the screen owns (plate art by `interactable`, row and slot selection, the backdrop per state, layout-group positions). Nothing generates or re-bakes these prefabs from code. `ScreenPrefabTests` enforces this, including a source scan of `Assets/Scripts/UI/Screens/`.
  - **Exception, owner decision 2026-11-06** (closes code-review v2 #16): `CathedralAtmosphereEffect` (`Assets/Scripts/UI/CathedralAtmosphereEffect.cs`), on the `CathedralAtmosphere` object in `CharacterSelect.unity`, builds its backdrop in code.
    - **It builds:** 3 fog decks, the dais glow and sweep, and `dustCount` motes (18 by default), plus 4 procedurally generated textures (fog, glow, mote, sweep).
    - **Its limits:** it builds once, from `Awake` / `EnsureBuilt`; it never writes to the scene or a prefab; and it animates on its own nested canvas (code-review v2 #15).
    - **Scope:** it is the only Character Select code that may construct GameObjects or draw textures at runtime. Anything else that does still breaks this rule.
- **Do not change:** `Server Files/PSM_Client/Bin/ps_*.exe`, `sdev.dll`, `sdev-login.dll`, `sdev-db.dll` (changing a hook breaks the live desktop client and every connected player); `Server Files/PSM_Client/Bin/Config/` (production configuration, and it carries DB account names); `Server Files/PSM_Client/Bin/Data/`; `Server Files/PSM_Server/`; `Shaiya Core Client/` (the desktop client must keep connecting unchanged); `Database/*.bak`; `Assets/Scripts/Data/**` (T00001); `Assets/Scripts/Input/**`, `Core/**` (T00002); `Assets/Scripts/UI/Cards/**` and `Hud/**` (T00003 — AC-26 requires this ticket to add a provider, not edit a card); `Assets/Scripts/Combat/**`, `Entities/**` (T00006); `Tools/`, `tools/` (except `tools/DevServer/`, this ticket's development server, D-18), `graphify-out/`, `.agents/specs/shaiya-mobile/ROADMAP.md`.
- **Known pitfalls:** Unity APIs may only be touched on the main thread — every socket callback must cross `MainThreadDispatcher`, and a direct `Debug.Log` from the socket thread will throw or crash intermittently. iOS IL2CPP strips and AOT-compiles: a reflection-based serialiser passes in the Editor and fails on device, which is why FR-03 is hand-written and MT-04 is a device test. A `length` field read from the wire must be bounds-checked *before* it is used to size anything (AC-07) — this is the classic remote allocation attack. `data` arriving split across TCP reads is the normal case, not an edge case; a reader that assumes one read equals one packet will work on loopback and fail on a real network. Reconnecting without clearing `WorldState` silently duplicates every visible entity. The server configs show `ServerPort` blank for all three daemons, so the ports are compiled into the binaries and cannot be read from configuration.
- **Config / environment:** `NetworkConfig` holds host, ports and the framing descriptor, defaulting to `127.0.0.1`, login `30800`, game `30810` (D-08) and A-03’s framing layout (D-09). **A host or port is never assigned in source** (D-04): the only runtime override is FR-09's development-build `PlayerPrefs` key, and it covers the host alone. T00005's own code needs no package beyond T00002's set. The branch also carries three Editor packages by the owner's decision of 2026-11-06 (verify v1 #13's exception below). No T00005 code uses them:
  - `com.unity.ai.assistant` 2.21.0-pre.2 — its relay runs the owner's Unity MCP server (`.mcp.json` → `tools/unity-mcp-server.sh`, which stays untracked per verify v5 #6).
  - `com.unity.ai.inference` 2.6.1 — a top-level package that nothing else depends on, the assistant included. It removes `SENTIS_ANALYTICS_ENABLED` from the Standalone scripting defines on every Unity launch, so `ProjectSettings.asset` shows that one-line diff after any Editor or batch run.
  - `com.unity.device-simulator.devices` 1.0.1 — device definitions for the Device Simulator (`2431807`).

  A device build needs Android and iOS network permissions (Android `INTERNET` is default; iOS requires no entry for outbound TCP). **Local development (D-18):** `docker compose up -d` and `./restore-databases.sh` at the repository root restore the six databases into `shaiya-mssql`; `python3 tools/DevServer/dev_server.py` from `shaiya-mobile/` then listens on 30800 / 30810 (`SHAIYA_DB_CONTAINER` names another container). Restart it after `opcodes.json` or the roster layout changes; it reads `opcodes.json` once, at start.
- **Deployment / rollback:** Ships with the client build. Rollback is `git revert` of the T00005 branch merge; T00003's cards revert to `MockPlayerStateProvider` and the client runs offline with mock state.
- **Review findings:** from `/webkit-verify` v1 (2026-10-31), fixed in fix pass v1.1 (2026-11-01). Each line is
  a rule the code must keep:
  - verify v1 #1 — `GameClient.Notice` and `ReturnToLogin` must have a live subscriber in the composition root;
    the player is returned to the Login scene and shown the notice → fixed 2026-11-01
  - verify v1 #2 — `SessionStore` must be given a real platform store (Android Keystore / iOS Keychain);
    `UnavailableSecureStorage` is the Editor fallback, never the shipped selection → fixed 2026-11-01
  - verify v1 #3 — a session token is persisted only when the login response carried `Resumable` (D-11)
    → fixed 2026-11-01
  - verify v1 #4 — a token the server rejects ends the session with "Session expired" on the first rejection;
    it is never retried through the backoff (EC-03) → fixed 2026-11-01
  - verify v1 #5 — nothing on the receive path may allocate per packet; float fields use
    `BitConverter.Int32BitsToSingle`, never `GetBytes` (NFR-02) → fixed 2026-11-01
  - verify v1 #6 — the main-thread drain runs under a per-frame budget and continues next frame; one `Update`
    never processes the whole queue (NFR-02) → fixed 2026-11-01
  - verify v1 #7 — no screen may fabricate a server list, character list or session token in a player build;
    with no login response the client returns to login → fixed 2026-11-01
  - verify v1 #8 — an empty server list surfaces as "Cannot reach server" (EC-02) → fixed 2026-11-01
  - verify v1 #9 — a server list entry with an empty name is skipped at the parse boundary (§13 Validation)
    → fixed 2026-11-01
  - verify v1 #10 — the password is cleared only when the server rejected it; an unreachable host retains the
    form (Flow 1) → fixed 2026-11-01
  - verify v1 #11 — every type in `PacketSerializer.RegisteredTypes` has a round-trip test, enforced by a guard
    test (AC-09) → fixed 2026-11-01
  - verify v1 #12 — assets §8 marks "unchanged by this ticket" stay unchanged; re-serialisation churn is reverted, not merged → fixed 2026-11-01
  - verify v1 #13 — a branch carries only its own ticket's work; unrelated changes move to their own branch → fixed 2026-11-01.
    **Exception, owner decision 2026-11-06** (closes verify v5 #7): branch `T00005` also carries the work below. Splitting it
    would revert pushed commits (`40c9fd3` mixes this ticket's FR-11 popups with T00017's layout), and the owner's Unity
    MCP server needs `com.unity.ai.assistant`.
    - **T00017**, Character Select redesign: the dais (`CharacterDaisPreview`, `WeaponMount`, `WeaponModelTable`, the rig
      and `CharacterPreview` layer), `CharacterSidePanel`, `KillRankTable`, `FitHeightToParent` and the roster pages.
    - **T00004**, asset pipeline: `Assets/Editor/AssetPipeline/**`, `Assets/Scripts/Formats/**` and their Art tests.
    - **T00001:** `tests/DataBridge.Tests/DataParityTests.cs`.
    - The three Editor packages listed under **Config / environment**.

    Nothing else may join the branch under this exception; it lists everything allowed. Each carried item stays graded
    by its own ticket: T00005's verify grades T00005's spec only, and **T00017 needs its own `/webkit-verify T00017`
    before the merge request**. Verify v5 #5 and #6 still bind: the T00003 prefabs and `tools/` stay as they are on
    `main`.
  - code-review v1 #1 — `MainThreadDispatcher.Post` never throws; socket-thread callers get `false` and stop
    → fixed 2026-11-01
  - code-review v1 #2 — one request/response exchange at a time, and the screen locks its buttons while one is
    in flight → fixed 2026-11-01
  - code-review v1 #3 — JNI calls that pass null name their exact signature; a failed bridge logs an error, not
    a warning → fixed 2026-11-01 (device-verified only by MT-05)
  - code-review v1 #4 — a token the server rejects ends the session on every path, not only on reconnect
    → fixed 2026-11-01
  - code-review v1 #5 — ~~screens build their UI at runtime only;~~ nothing writes to a scene in edit mode
    → fixed 2026-11-01. The struck half was superseded on 2026-11-04 by D-16 (screens are authored prefabs; see
    **UI architecture** above). The edit-mode half still holds.
  - code-review v1 #6 — all UI text uses TextMeshPro, the project's stack → fixed 2026-11-01
  - code-review v1 #7 — credentials outside ASCII are refused with a reason, never silently transliterated
    → fixed 2026-11-01
  - code-review v1 #8–#10 — sprite cache drops destroyed entries; the scene-loader seam is `internal`; the
    Android preferences handle is disposed → fixed 2026-11-01
  - verify v2 #1 — every field a screen reads must be declared: `UI.Screens` must compile, because
    `Tests.EditMode` and `Tests.PlayMode` both reference it and a break there blocks every automated check
    this ticket has → fixed 2026-11-01
  - verify v2 #1 (corollary) — a screen's `BuildUi` runs from `OnEnable`, which fires on `AddComponent`, so it
    must not call `NetworkSessionManager.EnsureInstance()`; the composition root is resolved in `Start`, or a
    real session manager is stood up inside every test that builds the screen → fixed 2026-11-01. Since D-16
    the `OnEnable` work is `BindUi`, and tests mount the screen prefabs instead of adding the component; the rule
    is unchanged.
  - verify v2 #3 — generated assets that §8 marks "unchanged by this ticket" stay reverted, and the
    `Assets/Editor` prefab builders are not re-run on a feature branch: they rebuild from new `GameObject`s,
    so every run rewrites every `fileID` → fixed 2026-11-01
  - verify v2 #3 (exception, do not revert) — `Assets/TextMesh Pro/.../LiberationSans SDF - Fallback.asset` is a
    stale-serialization upgrade (`serializedVersion: 6 → 8`), not churn; reverting it is a symptom fix that
    returns on the next Editor session. Commit the upgraded form once → investigation.md §9, 2026-11-01
  - verify v2 #2 — the default host belongs in the `NetworkConfig` asset, never assigned in code (D-04,
    §14 Config/environment); a player-entered override is a separate, specified feature (FR-09)
    → fixed 2026-11-01; closed by verify v3 once spec v1.2 authorised the override
  - design-review v1 #1 — every interactive rect is sized through `CanvasMetrics.Dp()`, never in raw
    canvas units: one dp is 2.625 units, so a control written as "48" is 18 dp. Neighbours stay at least
    8 dp apart (`mobile-game.md` §2.B) → fixed 2026-11-01. Since D-16 the sizes are entered in the prefab, in
    canvas units: the floor is 126 units (`CanvasMetrics.Dp(48)`) and the gap 21 units, and
    `ScreenTouchTargetTests` measures every control a player can touch, except the controls the owner chose to
    draw at their design size: `OwnerTouchExceptions.Login` and `.CharacterSelect` (D-19). Every popup, and any
    control not on those lists, is still measured
  - design-review v1 #2 — no user-facing text is drawn straight onto background art; it gets a surface
    (`CardPalette.LoginScrim`) so its contrast is a property of the palette, not of the artwork behind it
    → fixed 2026-11-01
  - verify v3 #4 — the development-only widening of the D-10 guard, and the host editor itself, must be
    **removed at compile time** (`#if DEVELOPMENT_BUILD || UNITY_EDITOR`), never decided by a runtime read
    such as `Debug.isDebugBuild`: §13 requires a release binary not to contain those branches at all
    → fixed 2026-11-01
  - investigation (T00019 report, fixed on this branch) — a scene places its screen prefab **whole**: it
    may override properties, but never removes a GameObject or component from the instance. A removal
    nulls the prefab's references in that scene only, so `CharacterSelect.unity`'s deleted `StatusPanel`
    made `ShowServers` throw before the first server row. `ScreenPrefabTests.TheScene_RemovesNothingFromItsScreenPrefab`
    guards both scenes → fixed 2026-11-04
  - investigation (T00016 report, fixed on this branch) — the Remember Me check box must reference its
    rounded-corner art; a sliced `Image` with no sprite renders as white squares
    (`ScreenPrefabTests.NoSlicedImage_IsMissingItsSprite`, `TheRememberMeToggle_WearsItsRoundedArt`) → fixed 2026-11-04
  - direct fix session (owner, on this branch, 2026-11-06) — every graphic of a screen is drawn at the canvas
    depth: no nested prefab carries a z offset that its children cancel. `CharacterSelectionUI.prefab` placed the
    side column at local z 32,118 and each row cancelled it, so a row added without the cancelling value (the
    roster's page bar) sat 34,815 units deep on the overlay canvas: not drawn, yet still clickable. The offset is
    now 0 throughout (`ScreenPrefabTests.EveryGraphic_IsDrawnAtTheCanvasDepth`: within 1 unit of z 0) → fixed 2026-11-06
  - direct fix session (owner, on this branch, 2026-11-06) — the server list must not wait on the dais: the
    `CharacterSelect` scene instances the slim `<Body>_Dais.prefab` (controller with the select and stance clips
    only) and never a full body prefab or controller, because `LoadScene("CharacterSelect")` blocks the
    hand-over after login (Flow 1 step 3 → 4). The full controllers pulled in 1,166 clips (measured 5.6 s of a
    7.3 s cold load; now 1.1–1.5 s in the Editor). `ScreenPrefabTests.TheDais_BodiesInstanceTheirSlimDaisPrefabs`
    guards it; **Shaiya > Use Dais Bodies In Character Select** (`DaisBodyWiring`) re-points the scene after a
    pipeline rebuild → fixed 2026-11-06
  - verify v5 #5 — T00003's HUD and card prefabs (`Cards/{CharacterSheetCard,ItemMallCard}`, `CombatActionWheel`,
    `HUDCanvas`, `VirtualJoystick`, `Hud/{QuickPotionBar,SideUtilityBar,StatusHud}`) stay byte-identical to `main` on
    this branch. A prefab builder re-run is not merged: in `84a4bdb` one re-pointed 24 `TouchScaleFeedback` targets
    and cleared `StatusHud`'s PortraitFrame sprite (`HudDesignTests.PortraitFrame_KeepsItsRoundFrameSprite`)
    → fixed 2026-11-06
  - verify v5 #6 — no file under `tools/` changes on this branch except `tools/DevServer/`, and no database password
    is written into source. A connection string comes from the environment only → fixed 2026-11-06
  - verify v5 #7 — the branch carries T00005's work plus exactly the list in verify v1 #13's exception above. Anything
    else moves to its own branch, and T00017 is verified against its own spec before the merge request
    → resolved 2026-11-06 by the owner's exception
  - code-review v2 #11 — once an edit is sent, its popup's CANCEL is locked and the popup cannot be reopened over
    it; a sent request cannot be taken back, and its late answer must not close or overwrite another popup
    → fixed 2026-11-06
  - code-review v2 #12 — while a request is in flight, the whole roster is locked: rows, cards created by a page
    turn, the page bar, the header actions and READY; a click mid-request changes no selection → fixed 2026-11-06
  - code-review v2 #13 — a Character Select overlay element anchored at its layer's bottom-left is positioned from
    that corner, never from the layer's centred rect (`CathedralAtmosphereEffectTests` keeps every mote inside the
    layer) → fixed 2026-11-06
  - code-review v2 #14 — a failed scene change gives the screen being left back visible and taking taps, whether
    the load throws or loads nothing → fixed 2026-11-06
  - code-review v2 #15 — the animated cathedral layer rebatches on its own nested canvas (no raycaster), not on the
    screen canvas; a scene's root canvas is the one with no canvas above it → fixed 2026-11-06
  - code-review v2 #17–#22 — the side panel's plate count equals the roster's cards per page; a length read from a
    client data file is bounded before it sizes or slices anything; the development server matches accounts with
    `fullmatch`, binds before announcing itself, survives a socket error and answers a failed request; the
    dev-character script runs a writing section only when `@Confirm = 1`, and only on the named account
    → fixed 2026-11-06 (#19, a comment, needs no rule)
  - code-review v2 #16 — Character Select builds nothing in code except `CathedralAtmosphereEffect`, within the UI
    architecture exception above: once, never writing the scene or a prefab, on its own nested canvas
    → resolved 2026-11-06 by the owner's exception

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | T00002 has landed, so the Unity project and assembly layout exist | — | **Confirmed 2026-10-31** — T00002 is Done, 21/21 tasks, all reviews APPROVED, merged to `main`. `Assets/Scripts/Input/` and the assembly definitions exist. (The spec text said "Draft, 0/21"; that was stale from 2026-10-25.) Note R00001 has since rebuilt the wheel — T00002 D-07 |
| A-02 | T00003 has landed, so `IPlayerStateProvider` exists to implement | — | **Confirmed 2026-10-31** — T00003 is Approved with plan Done, 28/28 tasks, merged to `main`. `Assets/Scripts/UI/State/IPlayerStateProvider.cs` exists with `InventorySlotState`. (The spec text said "Draft, 0/25"; stale from 2026-10-25.) D-05's one-line provider swap is therefore real work T00005 can do |
| A-03 | The protocol is length-prefixed with a uint16 length and uint16 opcode | **Reduced to a configuration change** by D-09: the layout is a `NetworkConfig.Framing` value, so a wrong guess re-points the descriptor instead of rewriting `PacketReader` | Still unobserved. Retained as the shipped default, no longer as a structural assumption |
| A-04 | `GameVersion=0x11093000` is the value the client presents in the handshake | Version rejection at login; one constant changes | Partially confirmed — `Server Files/PSM_Client/Bin/Config/ps_game.ini:16`; its position in the handshake is unverified. **Conflict found 2026-10-31:** `Server Files/PSM_Server/Config/PSMServer_Config.ini` carries `<sv_gameversion> = 0x08022100`. `PSM_Client/Bin` is the live stack — `PSM_Client/Config/PSM_Service.ini` registers the six Windows services from that folder — so `0x11093000` is the value to present; `PSM_Server` is the separate manager stack |
| A-05 | The login server brokers a server list rather than the client connecting to a game server directly | The login flow loses a step; `LoginClient` simplifies | Supported — `ps_login.ini:6` connects to the session server and `ps_session.ini:7-9` holds `GameServerCount=1`, `Game01=Core` |
| A-06 | A 65,535-byte `MaxFrameSize` accommodates every legitimate packet | A legitimate large packet is rejected as oversize; the constant rises | Unconfirmed — derived from a uint16 length field (A-03) |
| ~~A-07~~ | ~~The server issues a resumable session token~~ | — | Retired 2026-10-31 — D-11 removes the assumption by detecting the capability at runtime instead of assuming it, which also resolves its conflict with FR-06 |
| A-08 | The real server can supply the FR-10 fields and answer the FR-11 edits | Online time stays a placeholder (sent as its sentinel). The title and name-colour edits are answered `NotAllowed` or never answered (`Unreachable`, after the timeout), and the player sees the Flow 5 message. No client code changes, because the layouts and opcodes are data (D-09) | Partly. `PS_GameData.dbo.Chars` holds `Family`, `Job`, `Map`, `K1`, `Sex` and `CharName`, and `CharItems` holds the equipped weapon, so a server has a source for those and for a rename. **No column holds a total online time, a title or a name colour.** No packet for any of the three edits has been captured |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Spec the client architecture fully against a scripted fake server, and gate the concrete wire values (ports, framing widths, opcodes, cipher) behind Q-01 to Q-04 | Blocking the whole ticket until the protocol is known; specifying invented opcode values as if they were facts | User decision, 2026-10-25. Roughly 80% of this ticket — transport, framing discipline, AOT serialisation, secure storage, reconnection, state exposure — is independent of the wire values and can be built and tested now. Writing invented opcodes into a spec would make it a source of false truth, which is exactly what the spec is meant to prevent |
| D-02 | Serialisation is hand-written per packet type | A reflection-based or attribute-driven serialiser; a third-party library such as MessagePack | iOS IL2CPP forbids runtime code emit; a reflection serialiser passes in the Editor and fails on device. Hand-written readers also satisfy the mass-assignment defence in §13 |
| D-03 | The cipher sits behind `IPacketCipher` with a pass-through default | Hardcoding the cipher once it is known; leaving encryption until later | Lets every other layer be built and tested now, and confines the eventual Q-03 answer to one file |
| D-04 | Ports live in `NetworkConfig`, not in code constants | Hardcoding the ports once observed | Every `ServerPort` in the server configs is blank, so the ports are compiled into the binaries and must be discovered operationally; configuration keeps that discovery out of the source |
| D-05 | T00005 implements T00003's `IPlayerStateProvider` rather than the UI calling the network layer | Cards subscribing to `GameClient` directly | AC-26 makes the swap a one-line composition change with no UI edit, which is the whole point of T00003's D-01 |
| D-06 | A scripted `FakeShaiyaServer` is a first-class deliverable | Testing only against the live server | No live server is currently reachable (`GamePublicIP=127.0.0.1`, blank ports, `PS_GameDefs` in `RECOVERY_PENDING`), and adverse cases — split reads, oversize frames, dropped sockets — cannot be produced on demand against a real server. *(Corrected 2026-11-06: `RECOVERY_PENDING` was the state on 2026-10-25; the 2026-11-01 check found `PS_GameDefs` ONLINE, and the development database is now restored from `.bak` (D-13). The `ps_*` servers are still not reachable, so this decision stands.)* |
| D-07 | An unknown opcode is skipped and logged once per value; only an oversize frame closes the connection | Closing the connection on any unknown opcode | This build's `sdev` hooks add packets the client will not know; disconnecting on each would make the client unusable against its own server |
| D-08 | The client connects to **login `30800`** and **game `30810`** on `NetworkConfig.Host`; `ps_session.exe` is never a client endpoint | Discovering the ports operationally with `netstat` (the Q-01 plan); hardcoding them in source | Resolves Q-01 by evidence, not by operation. `Shaiya Core Client/updater.ini:3-5` -- the launcher shipped with this build -- reads `ServerIP=127.0.0.1`, `LoginPort=30800`, `GamePort=30810`, which is where the PC client already connects. Corroborated: the dword `30810` appears twice in `Server Files/PSM_Client/Bin/ps_game.exe`. `ps_session` is excluded because `ps_login.ini:6` and `ps_game.ini:7` list it under `[CONNECTION]` as a peer, and `ps_session.ini` carries no client-facing setting. D-04 still holds: these are `NetworkConfig` defaults, not constants |
| D-09 | The wire layout is **data, not code**: framing widths live in `NetworkConfig.Framing` and opcode values in `Assets/Resources/Network/opcodes.json` behind `OpcodeTable` | Compiling A-03's layout into `PacketReader` and the opcodes into `Opcodes.cs` (the v1.0 design), then revising the spec when Q-02 is answered | Resolves Q-02 without inventing wire values, which D-01 forbids. The framing and the opcode table cannot be observed from anything in this repository -- there is no emulator source under `Tools/`, and the values are compiled into `ps_login.exe` and `sdev.dll`. Making them data means the eventual capture is a config edit by whoever runs the capture, with no recompile, no spec version and no code review. It also unblocks TASK-19 and TASK-20, whose contract becomes `FakeShaiyaServer` |
| D-10 | Credentials are refused before the socket opens when `PassThroughCipher` is active and the host is not loopback | Leaving the pass-through default usable against any host; blocking all non-loopback use until Q-03 is answered | Resolves Q-03 as far as it can be resolved: the cipher itself is still unknown and D-03 still confines it to one file. What changes is the failure mode. A development default that silently sends a plaintext password to a real host is the kind of defect that ships; refusing is a four-line guard. It blocks nothing, because every test host is loopback |
| D-11 | Resume is **capability-detected**: use a resumable token if the login response carried one, otherwise return to login with the account ID prefilled. The password is never cached | Assuming a token exists (A-07); re-authenticating from a cached password | Resolves Q-04 without knowing the answer, and removes A-07's conflict with FR-06. Both branches are testable against `FakeShaiyaServer` now, so TASK-21 stops being blocked whichever way the real server behaves |
| D-12 | The client connects directly to `ps_login` and `ps_game`; no gateway | Building a gateway or proxy in this ticket | Resolves Q-05. A gateway solves problems not yet observed -- carrier NAT and handover -- and T00005 already survives a dropped socket through FR-07's backoff. MT-04 on a real device is what would justify one; until it fails, a gateway is speculative infrastructure. It stays in section 4 Not Included as a separate ticket |
| D-13 | A test server is stood up by **restoring the ~~seven~~ six `.bak` files** in `Database/`, not by recovering the `RECOVERY_PENDING` MDF. *(Corrected 2026-11-06: six files — `PS_Billing`, `PS_ChatLog`, `PS_GameData`, `PS_GameDefs`, `PS_GameLog`, `PS_UserData` — in `Shaiya Core Stable v1.4/Database/`. The database half is done for development: `docker-compose.yml` mounts that folder into the `shaiya-mssql` container and `restore-databases.sh` restores them. The six `ps_*` services are Windows services, so MT-01 still needs a machine that can run them.)* | Repairing `PS_GameDefs_Data.mdf` in place; treating MT-01 as unreachable | Resolves Q-06. `Database/PS_GameDefs.bak` (12.5 MB, 2026-06-20) and six siblings are intact, and `Installation Guide.txt:56` documents RESTORE DATABASE as the normal setup path -- so the stuck MDF is a discardable artifact, not the only copy. MT-01 becomes achievable; it still gates nothing, because D-06's fake server carries all 26 tasks |
| D-14 | The server host override is **development-only**: the gear button, the modal and the stored override exist only under the compile-time symbols `DEVELOPMENT_BUILD \|\| UNITY_EDITOR`, and in those builds D-10's guard also accepts the RFC 1918 private ranges | Shipping the modal in release with D-10 absolute (the feature then never works); an in-UI "send my password in cleartext" opt-in; trusting private ranges in every build | Ticket owner decision, 2026-11-01. FR-09 exists to let a test device reach a development PC, which D-10 forbids while `PassThroughCipher` is the only cipher — so without a decision the feature is dead code. Confining both the modal and the relaxation to development builds satisfies the real need and leaves §13 untouched where it matters: a shipped build has no host editor and no widened guard. The alternatives each weaken release security — an opt-in prompt is clicked through, and a hostile Wi-Fi network *is* a private LAN. The relaxation is compiled out, not a runtime flag |
| D-15 | The modal edits the **host only**; `LoginPort` and `GamePort` stay in `NetworkConfig` | Editing and persisting both ports; persisting the login port and deriving the game port as login + 10 | Ticket owner decision, 2026-11-01. D-08 established the ports from `updater.ini` as facts about this server build, not as per-player settings, so a port field invites drift from a value that is already known. It also removes the half-done behaviour that shipped on the branch, where the login port was editable in memory but never persisted and the game port was never touched at all. The login + 10 relationship is an inference about the server, not something this repository evidences, so it is not encoded |
| D-16 | The Login and Character Select screens are **authored in the Editor**: nested prefabs under `Assets/Prefabs/UI/{Common,Login,CharacterSelect}/` are the only source of the layout. Screen scripts bind, hold state and spawn only server rows, character slots and the scene-change overlay, all from authored prefabs (§14 UI architecture) | Prefabs baked from C# fallback builders (`ScreenPrefabBuilder`, the state on 2026-11-03); building the screens in code at runtime (code-review v1 #5); keeping a code fallback for headless tests | Ticket owner request, 2026-11-04 (`refactor-implementation.md`, carried out by `/webkit-refactor`, `refactor.md` v1). With C# as the source, every Editor change was lost. Re-running the builder overwrote the prefab. `ScreenImageSkin` re-drew 78 sprites on `Awake`. An unwired prefab made the screen destroy the authored roster and rebuild it on every visit. The test fallback is dropped too, although `mobile-game.md` §2.B allows one, because the builders it needs are the code that kept overwriting the prefabs; the tests mount the real prefabs instead |
| D-17 | The character list entry gains **Family, Job, Map, OnlineSeconds, Kills, WeaponType, WeaponTypeId and Sex** after Level, and three **edit exchanges** (rename, title, name colour) share one `CharacterEditResult` answer. All of it is provisional data under D-09: layouts in `PacketSerializer`, opcode values 775–780 in `opcodes.json`, none captured. A field with no source is sent as a sentinel | Waiting for a capture before adding any field (what T00017 §4 and T00007 A-04 assumed); one response type per edit; sending the class as a display string; leaving the header's edit buttons inert (T00017 D-07) | Ticket owner request, 2026-11-05 (commits `c6030db`, `49e651c`). The Character Select redesign (T00017) shows class, race, location, rank, weapon and gender per character, and the owner wanted the header buttons to act. D-09 already makes a wrong layout guess a data edit, so adding the fields now costs one edit later, not a redesign. Each field mirrors a real `PS_GameData` column so a server has a source for it; online time, title and colour do not (A-08). The packet layer is this ticket's (§4 Included: `PacketSerializer`, `GameClient`), so the contract is specified here; T00017 consumes it |
| D-18 | A **local development server**, `tools/DevServer/dev_server.py`, stands in for `ps_login` / `ps_game` on `127.0.0.1:30800` / `30810`. It speaks the provisional protocol, checks accounts against and reads characters from the restored local database **read-only**, and answers every character edit `NotAllowed`. The Editor uses it when it listens on the login port and starts `EmbeddedDemoServer` otherwise. `dev_characters.sql` edits test characters in that local database by hand, through the game's own procedures | Only the embedded mock roster; running the `ps_*` stack (MT-01); letting the client read the database (forbidden by `mobile-game.md` §2.C) | Ticket owner, 2026-11-05 (commit `997e30f`). The redesigned roster and dais need real characters (race, class, gender, weapon) from the game's data, and the `ps_*` binaries are Windows services that the current macOS machine does not run. It is not shipped (it lives outside `Assets/`). **It proves nothing about the real wire format**: it implements this client's provisional layout, so D-09 and MT-01 stand |
| D-19 | Login and Character Select draw the controls listed in `Assets/Tests/Shared/OwnerTouchExceptions.cs` at their **design size**, below `mobile-game.md` §2.B's 48 dp floor. Character Select: the action bar, the three header actions, the roster cards and the roster's page buttons. Login: the original form's controls. `ScreenTouchTargetTests` skips exactly those names and still measures everything else, every popup included | Scaling the designs up to 48 dp (design-review v1 #1's fix); dropping the touch test | Ticket owner decision, 2026-11-05 ("follow the design"), extended 2026-11-06 to the page buttons. A listed name the screen no longer has fails the test, so the exception cannot outlive its controls. The trade-off is smaller targets on small phones; the device checks (MT-02, MT-03, MT-06) are the first time it will be seen on one |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| ~~Q-01~~ | ~~What TCP ports do the daemons listen on?~~ | -- | Resolved 2026-10-31 -- **D-08**: login 30800, game 30810, from `updater.ini` |
| ~~Q-02~~ | ~~What is the packet framing, and is there an opcode table?~~ | -- | Resolved 2026-10-31 -- **D-09**: still unobserved, but moved out of code into data, so answering it is a config edit |
| ~~Q-03~~ | ~~Which cipher does the handshake use?~~ | -- | Resolved 2026-10-31 -- **D-10**: still unknown; D-03 confines it and the pass-through default is now refused off loopback |
| ~~Q-04~~ | ~~Does the server issue a resumable session token?~~ | -- | Resolved 2026-10-31 -- **D-11**: detected at runtime instead of assumed; both branches built |
| ~~Q-05~~ | ~~Direct connection or a gateway?~~ | -- | Resolved 2026-10-31 -- **D-12**: direct; a gateway is a separate ticket if MT-04 shows it is needed |
| ~~Q-06~~ | ~~Can a test server be restored?~~ | -- | Resolved 2026-10-31 -- **D-13**: yes, by restoring `Database/*.bak`; the stuck MDF is discardable |

**None open.** Three were answered by evidence in this repository (Q-01, Q-05, Q-06). Three could not be -- the framing, the opcode values and the cipher are compiled into `ps_login.exe` and `sdev.dll`, and nothing here decodes them. For those, D-09 to D-11 change where the unknown lives rather than claiming to know it: each becomes a data file or a runtime check, so the real answer lands without a spec version or a code change. **No invented wire value appears anywhere in this spec**, which is what D-01 set out to protect.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-25 | Initial | Created specification | — | All |
| 1.1 | 2026-10-31 | Minor | A-01 and A-02 corrected: T00002 (21/21 Done) and T00003 (28/28, plan Done) have both landed and merged; the spec recorded them as Draft at 0 tasks | Stale since 2026-10-25; found while updating those tickets on 2026-10-31. Minor: no requirement changes, and the dependency was already assumed true | 15 |
| 1.1 | 2026-10-31 | Major | All six open questions resolved into D-08 to D-13. Ports fixed at 30800/30810; framing and opcodes moved from code into data; credentials refused under a pass-through cipher off loopback; resume capability-detected; direct connection confirmed; test server restored from `.bak`. A-07 retired, A-03 demoted to a default, A-04 annotated with a `GameVersion` conflict. AC-29 to AC-32 added; section 13 gains a Transport Confidentiality rule | Ticket owner instructed the open questions be decided (2026-10-31). Major because it changes what gets built: `Opcodes.cs` becomes `OpcodeTable` over a data asset, `NetworkConfig` gains a framing descriptor, and five blocked tasks are released | 4, 6, 8, 10, 13, 14, 15 |
| 1.1 | 2026-11-01 | Minor | Review findings recorded — /webkit-fix T00005 --verify (run v1): #1–#11 fixed and confirmed by their own regression tests; #12 and #13 remain open as branch hygiene | Bookkeeping only: no requirement changed, and the implementation now matches what §6, §11 and §13 already required | §14 |
| 1.1 | 2026-11-01 | Minor | Review findings recorded — /webkit-code-review T00005 (run v1), fixed by /webkit-fix --code-review: #1–#10, all closed | Bookkeeping only: no requirement changed. The fixes are correctness, lifecycle and consistency work inside what §6 and §13 already required | §14 |
| 1.1 | 2026-11-01 | Minor | Review findings recorded — /webkit-fix T00005 --verify (run v2): #1 and #3 fixed and confirmed by their own scenarios, #2 partially applied and **still open** pending a /webkit-specify decision on the host-override feature; Improvements #3–#6 fixed | Bookkeeping only: no requirement changed. #2's open half is flagged here because closing it *is* a requirement change — §8 Frontend does not cover a player-editable host, and §13 / D-10 constrain which host may receive credentials | §14 |
| 1.1 | 2026-11-01 | Minor | **Status Draft → Approved** on the ticket owner’s instruction | Approval of the specification as it stands at v1.1. No requirement, acceptance criterion or decision changed, and the version is unchanged; this records that the spec is no longer a draft | Metadata |
| 1.2 | 2026-11-01 | Major | **Server host override specified (FR-09).** A development-build-only gear button and "SERVER CONNECTION" modal on the Login screen set `NetworkConfig.Host` and persist it in `PlayerPrefs`; the host alone is editable (D-15). §13 Transport Confidentiality gains a build-dependent scope: in a development build the D-10 guard also accepts the RFC 1918 private ranges, while a release build keeps it absolute and ships no modal (D-14). Flow 4, FR-09, AC-33 to AC-37, EC-06 and EC-07 added; D-14 and D-15 recorded | The feature was built on the T00005 branch and kept on the owner's decision (verify v2 Finding #2), but no section authorised it: §8 Frontend gave the Login scene only account and password entry, and §4 did not list it. Major because it adds a user flow, a functional requirement and a build-dependent exception to a security rule. Status → In Review pending the owner's approval of v1.2 | 4, 5, 6, 8, 10, 11, 13, 14, 15, 16, Metadata |
| 1.2 | 2026-11-01 | Minor | D-14's condition restated from the runtime `Debug.isDebugBuild` to the compile-time symbols `DEVELOPMENT_BUILD \|\| UNITY_EDITOR` | Spec error found by verify run v3 (Case 1): D-14 contradicted §13 Transport Confidentiality, which requires the widening to be "compiled out of the shipped binary rather than being a runtime flag someone can set". `Debug.isDebugBuild` is a runtime property, so the two could not both be satisfied, and the implementation followed D-14 (Finding #4). §13's stronger rule is kept; the decision, its alternatives and its reasoning are unchanged, and no requirement moves | §15 (D-14) |
| 1.2 | 2026-11-01 | Minor | Review findings recorded — /webkit-fix T00005 --verify (run v3): #4 fixed and confirmed by its own regression test; #2 closed by the v3 re-test | Bookkeeping only: no requirement changed. #4 implements the mechanism §13 already required, and #2's deviation ended when v1.2 specified the feature | §14 |
| 1.2 | 2026-11-01 | Minor | Review findings recorded — /webkit-fix T00005 --design-review (run v1): #1 and #2 (HIGH) fixed, #3 (MEDIUM) fixed at the user's request | Bookkeeping only: no requirement changed. The touch-target and contrast rules were already `mobile-game.md` §2.B and WCAG AA; this records that the screens now meet them | §14 |
| 1.2 | 2026-11-01 | Minor | **Status In Review → Approved** on the ticket owner's instruction | Approval of specification v1.2 as it stands. v1.2 was a Major change (FR-09, the development host override) and was set to In Review pending this approval; the owner approved it verbally for the implement run on 2026-11-01 and has now confirmed it for the document. No requirement, acceptance criterion or decision changed, and the version is unchanged | Metadata |
| 1.2 | 2026-11-01 | Minor | **Status Approved → Done** — ticket closed. TASK-24 and TASK-25 were retired (plan revision 4) rather than completed: neither was ever attempted, because this machine has no iOS build module and no elevated shell. Their manual scenarios stay tracked in `verify.md` §6 | Closure bookkeeping. No requirement, acceptance criterion or decision changed. **AC-10 remains UNVERIFIED** — its device half is MT-04 in `verify.md` §6 — which verify v4's ✅ PASS (1 AC pending manual check) already accounts for | Metadata |
| 1.2 | 2026-11-04 | Minor | Screens re-described as **Editor-authored prefabs** (D-16). §8 Frontend lists the prefabs and view components the screens now consist of. §14 gains the UI architecture rule and §2.B among the conventions, and strikes the superseded half of code-review v1 #5. §4 Not Included names the parts of the editor-first brief that are new behavior | `/webkit-refactor` (`refactor.md` v1, 2026-11-04) moved the layout out of code, so §8 (two scripts, no prefabs) and §14 ("screens build their UI at runtime only") no longer described the code. Minor because this is a correction of implementation detail: no flow, requirement, contract, acceptance criterion or data model changed, and the plan is unaffected. Two first-visit differences in `refactor.md` §5 (Back button present on the first roster visit; no stale roster chrome over the first server list) are not decided here, because the spec describes neither state; they await the owner's confirmation | 4, 8, 14, 15 |
| 1.2 | 2026-11-04 | Minor | Review findings recorded — /webkit-fix T00019 --investigation, applied on this branch: the scene must not remove parts of its screen prefab (server list restored). Also records the T00016 Remember Me fix already on this branch | Bookkeeping only: no requirement changed. Both fixes restore what §8 Frontend and D-16 already describe | §14 |
| 1.3 | 2026-11-06 | Major | **Roster detail fields and character edit exchanges specified.** FR-10: the character list entry carries Family, Job, Map, OnlineSeconds, Kills, the equipped weapon and Sex, with sentinels for "not sent". FR-11 and Flow 5: rename, set title and set name colour through `GameClient`, with one `CharacterEditResult`, client-side validation and an exact message per answer. D-17 (provisional under D-09), D-18 (local development server `tools/DevServer/`), A-08 (no server column for online time, title or colour). AC-38 to AC-45, EC-08 to EC-10 and MT-08 added. §8 gains both wire layouts, the API rows, the server-side sources and the development server; §13 gains the edit role and five validation rows; §14 exempts `tools/DevServer/` from Do not change | **Reason:** the owner had both built on this branch on 2026-11-05 (commits `c6030db`, `40c9fd3`, `49e651c`, `997e30f`), and no section authorised them. **Major** because the `CharacterListResponse` layout in §8 Backend changes, three exchanges are added, and Flow 5 is a new user flow, all at the owner's request. **Impact:** Status Done → In Review; the ticket reopens. Plan rev 5 appends TASK-29 to TASK-33, whose code largely exists on the branch and is unconfirmed by any implement or verify run. T00017's spec (§4, D-07, FR-01, FR-05) and T00007 A-04 still describe the old roster and inert edit buttons, and need their own `/webkit-specify` runs | 4, 5, 6, 8, 10, 11, 12, 13, 14, 15, Metadata |
| 1.3 | 2026-11-06 | Minor | D-19 recorded: the owner's touch-target exceptions (`OwnerTouchExceptions`), with design-review v1 #1's rule in §14 amended to match. Two §14 rules from the 2026-11-06 direct fix sessions: every graphic at canvas depth, and the slim dais bodies so the server list does not wait on 1,166 clips | Records owner decisions and fixes already on the branch, each guarded by a test. No requirement, contract or acceptance criterion changed | 14, 15 |
| 1.3 | 2026-11-06 | Minor | Corrections. Flow 4's entry point, FR-09, AC-37 and §13 Transport Confidentiality now name the compile-time symbols `DEVELOPMENT_BUILD \|\| UNITY_EDITOR`; the 2026-11-01 correction of D-14 had missed these four. D-06 and D-13 facts corrected: six `.bak` files, not seven; `PS_GameDefs` is no longer `RECOVERY_PENDING`; the development database is restored in Docker. §8 Frontend no longer lists the removed `CharacterInformation.prefab`. `refactor.md` §5's first open difference (Back present on the first roster visit) is moot, because the owner deleted Back (commit `0035090`, T00017 D-14); the second is still undecided | Spec errors and stale facts (the D-06/D-13 pair was handed to this skill by the 2026-11-01 reconnaissance). No requirement moves | 5, 6, 8, 10, 13, 15 |
| 1.3 | 2026-11-06 | Minor | Review findings recorded — /webkit-fix T00005 --verify (run v5): #5 and #6 fixed; #7 not fixed (owner decision, pending a §14 amendment by /webkit-specify) | Bookkeeping only: no requirement changed. Both fixes restore what §8 and §14 already required | §14 |
| 1.3 | 2026-11-06 | Minor | §14: verify v1 #13's branch rule gains the owner's exception. Branch `T00005` carries T00017's redesign and dais, T00004's asset pipeline, T00001's `DataParityTests` and three Editor packages; each stays graded by its own ticket, and T00017 is verified before the merge request. The Config line no longer says "no new package" for the branch and lists the three packages, with `ai.inference`'s define side effect | **Reason:** owner decision, 2026-11-06, answering verify v5 #7, which `/webkit-verify` routed here because only `/webkit-specify` may change a §14 rule. **Minor** because no flow, data model, API contract or business requirement changes: it is a branch-composition rule, and T00005's requirements and ACs are untouched. Plan unaffected (no task). Closing #7 in `verify.md` is `/webkit-fix`'s bookkeeping | §14 |
| 1.3 | 2026-11-06 | Minor | Review findings recorded — /webkit-fix T00005 --verify (run v5, fix pass v5.2): #7 already resolved by the §14 exception | Bookkeeping only: no requirement changed | §14 |
| 1.3 | 2026-11-06 | Minor | Review findings recorded — /webkit-fix T00005 --code-review (run v2): #11–#15 and #17–#22 fixed; #16 not fixed (owner decision: the procedural cathedral layer is to become a named exception to the UI architecture rule, via /webkit-specify) | Bookkeeping only: no requirement changed | §14 |
| 1.3 | 2026-11-06 | Minor | §14 UI architecture (D-16) gains a named exception: `CathedralAtmosphereEffect` may build its layers (3 fog decks, dais glow and sweep, `dustCount` motes) and 4 procedural textures in code, once, on its own nested canvas. It is the only Character Select code allowed to | **Reason:** owner decision 2026-11-06 on code-review v2 #16, choosing the exception over rewriting the 519-line effect with baked textures and 23 authored scene objects. **Minor** because no flow, data model, contract or requirement changes; it scopes an implementation rule. Plan unaffected. Closing #16 in `code-review.md` is `/webkit-fix`'s bookkeeping | §14 |
| 1.3 | 2026-11-06 | Minor | Review findings recorded — /webkit-fix T00005 --code-review (run v2, fix pass v2.2): #16 already resolved by the §14 exception | Bookkeeping only: no requirement changed | §14 |
