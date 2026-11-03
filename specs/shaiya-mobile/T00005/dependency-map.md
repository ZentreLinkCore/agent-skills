# Dependency Map — Authoritative Network Client & Packet Bridge

| Field | Value |
| --- | --- |
| Ticket | T00005 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

## 1. Chains

Solid edges exist on disk today and are evidenced in §2 — they describe the **server stack as configured**. Dashed edges are the client half this ticket will create; no node in them exists yet (every path checked → `ABSENT`).

```mermaid
flowchart LR
  subgraph server["Server stack (exists, not modified)"]
    login["ps_login.exe · MaxConnection 3000"] --> session["ps_session.exe"]
    session --> game["ps_game.exe · MaxConnection 1000 · Game01=Core"]
    game --> dbagent["ps_dbAgent.exe"]
    dbagent --> gamedefs[("PS_GameDefs")]
    dbagent --> gamedata[("PS_GameData")]
    login --> userdata[("PS_UserData")]
    sdev["sdev.dll · sdev-login.dll · sdev-db.dll"] -.hooks.-> login
    sdev -.hooks.-> game
  end

  cli["LoginClient.cs"] -.TCP.-> login
  cli -.-> charsel["CharacterSelect flow"]
  gcli["GameClient.cs"] -.TCP.-> game
  sock["AsyncSocketClient.cs"] -.-> cli
  sock -.-> gcli
  ser["PacketSerializer.cs"] -.-> sock
  crypt["PacketCrypto.cs"] -.-> sock
  ver["GameVersion 0x11093000"] -.-> cli
  gcli -.-> disp["MainThreadDispatcher"]
  disp -.-> state["PlayerState / WorldState"]
  state -.-> ui["Card UI + HUD · T00003"]
  state -.-> combat["Entity sync · T00006"]
  secure["platform secure store"] -.-> cli
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `ps_login.exe` | `ps_session.exe` | connects (`Session=127.0.0.1`) | [Server Files/PSM_Client/Bin/Config/ps_login.ini:6](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_login.ini#L6) |
| `ps_session.exe` | game server list | advertises `GameServerCount=1`, `Game01=Core` | [Server Files/PSM_Client/Bin/Config/ps_session.ini:7-9](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_session.ini#L7-L9) |
| `ps_game.exe` | `ps_dbAgent.exe`, `ps_gameLog.exe`, `ps_session.exe` | connects to each | [Server Files/PSM_Client/Bin/Config/ps_game.ini:6-9](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L6-L9) |
| `ps_login.exe` | `PS_UserData` | authenticates accounts against it | [Server Files/PSM_Client/Bin/Config/ps_login.ini:9](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_login.ini#L9) |
| `ps_game.exe` | `PS_GameDefs`, `PS_GameData` | reads definitions and character state | [Server Files/PSM_Client/Bin/Config/ps_game.ini:11-12](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L11-L12) |
| `ps_game.ini` `GameVersion=0x11093000` | client handshake | the protocol version a client must present | [Server Files/PSM_Client/Bin/Config/ps_game.ini:16](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L16) |
| `ps_game.ini` `GamePublicIP=127.0.0.1` | client connection target | the endpoint advertised to clients | [Server Files/PSM_Client/Bin/Config/ps_game.ini:15](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_game.ini#L15) |
| `sdev.dll`, `sdev-login.dll`, `sdev-db.dll` | login, game and DB paths | hook and modify stock protocol behaviour | [Server Files/PSM_Client/Bin/](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/) |
| `shaiya-mobile.yml` after_release | `sdev.dll` protocol compatibility | the release checklist names this dependency | [.agents/config/shaiya-mobile.yml:31-33](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L31-L33) |
| `mobile-game.md` §2.C | client never opens a MSSQL connection | forbids a direct DB path, forcing everything through packets | [.agents/rules/conditional/mobile-game.md:43-46](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L43-L46) |

**Not evidenced, and deliberately absent from the table:** listening ports (every `ServerPort` blank), packet framing, opcode numbering and the encryption scheme. These are `context.md` §6 Open Questions, not facts.

No client-side code edge can be evidenced: the graph contains 0 C#/Unity nodes — [graphify-out/graph.json](file:///C:/ShaiyaServer/graphify-out/graph.json).

## 3. Callers That Must Keep Working

No client callers exist — `graphify affected` has no node to run against and every client path checked is `ABSENT`. The constraint runs the other way: this ticket must keep working against a **server that will not be changed**.

| Must keep working | Why it constrains T00005 | Evidence |
| --- | --- | --- |
| `ps_login.exe` / `ps_session.exe` / `ps_game.exe` | The live desktop client authenticates through the same daemons; the mobile client adapts to the existing protocol, never the reverse | [Server Files/PSM_Client/Bin/](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/) |
| `sdev` hook DLLs | They define this build's actual packet behaviour; a change here would break the desktop client too | [.agents/config/shaiya-mobile.yml:31-33](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L31-L33) |
| `Shaiya Core Client/Game.exe` | The existing desktop client must keep connecting to the same server while the mobile client is developed | [Shaiya Core Client/Version.ini:2-4](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/Version.ini#L2-L4) |

Downstream consumers, both unbuilt: T00003's cards and HUD need live inventory, equipment, gold and HP/MP/SP; T00006's entity sync needs position, spawn and combat packets — [.agents/specs/shaiya-mobile/ROADMAP.md:27-30](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L27-L30).
