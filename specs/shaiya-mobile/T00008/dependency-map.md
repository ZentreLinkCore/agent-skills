# Dependency Map — Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity

| Field | Value |
| --- | --- |
| Ticket | T00008 (shaiya-mobile) |
| Context Run | v1 — 2026-11-18 |

## 1. Chains

```mermaid
flowchart LR
  subgraph Inventory & Stats
    invModal["ShaiyaPcInventoryModal"] --> prov["ServerPlayerStateProvider / IInventoryActionHandler"]
    prov --> pstate["PlayerState"]
    gc["GameClient"] --> pstate
    pstate --> hud["StatusHud / ShaiyaPcHudStyler"]
    pstate --> wb["WorldBootstrap (armor, weapon, mount, glow)"]
    invModal --> db["GameDatabase (gamedefs.db)"]
  end

  subgraph NPCs, Quests & Shops
    tap["WorldBootstrap.TryTapTarget"] --> tgt["TargetLockController (TargetIsNpc)"]
    labels["Map1NpcLabels"] --> wb
    dev["DevServer (dev_server.py / world.py)"] --> gc
  end

  subgraph PC VFX Parity
    seff["ShaiyaSeffReader / PcWeaponGlowBuilder"] --> glowCat["PcWeaponGlowCatalog"] --> glowPlay["PcWeaponGlowPlayer"]
    eft["ShaiyaEftReader / PcCombatEffectsBuilder"] --> eftCat["PcCombatEffectCatalog"] --> eftPlay["PcCombatEffectPlayer"]
    wb --> glowPlay
    wb --> eftPlay
    wb --> pe["PlayerEntity (weapon & attack anims)"]
  end
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `ShaiyaPcHudStyler.StyleMenuButtons` | `ShaiyaPcInventoryModal.Toggle` | opens modal | `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:878-882` |
| `ShaiyaPcInventoryModal.OnPrimaryAction` | `IInventoryActionHandler` | mutates local state today (no packet) | `Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs:667-717` |
| `ServerPlayerStateProvider` | `PlayerState` | delegates `Bag`/`Equipment`/`Gold`/`Move`/`Equip`/`Unequip`/`Use`/`Drop` | `Assets/Scripts/Network/State/ServerPlayerStateProvider.cs:11-41` |
| `GameClient` | `PlayerState` | applies inbound `ResourceUpdate`, `PlayerInfoUpdate`, `InventoryUpdate` | `Assets/Scripts/Network/GameClient.cs:31,112-114`; `Assets/Scripts/Network/State/PlayerState.cs:22-49` |
| `ShaiyaPcInventoryModal.SyncWeaponVisual` / `SyncEquipmentVisuals` | `WorldBootstrap` | updates 3D weapon, armor, cape, mount | `Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs:846-872`; `Assets/Scripts/Combat/WorldBootstrap.cs:307-405` |
| `QuickPotionBar.RaiseQuickSlot` | `MobileInputManager.TriggerQuickSlot` | publishes `QuickSlot` event (currently unsubscribed) | `Assets/Scripts/UI/Hud/QuickPotionBar.cs:202-205`; `Assets/Scripts/Input/MobileInputManager.cs:338-347` |
| `WorldBootstrap.OnEntitySpawned` | `Map1NpcLabels.Resolve` | resolves Map 1 NPC titles/names from `1.svmap` + `NpcQuest.SData` | `Assets/Scripts/Combat/WorldBootstrap.cs:1881-1885`; `Assets/Scripts/Entities/Map1NpcLabels.cs:4` |
| `WorldBootstrap.TryTapTarget` | `TargetLockController` | locks NPC (`TargetIsNpc`) without combat/interaction | `Assets/Scripts/Combat/WorldBootstrap.cs:879-902,1627` |
| `WorldBootstrap.LateUpdate` | `PcWeaponGlowPlayer.Bind` / `Tick` | drives weapon glow from `EnchantLevel` & `Equipment[5]` | `Assets/Scripts/Combat/WorldBootstrap.cs:826-843`; `Assets/Scripts/UI/Screens/PcWeaponGlowPlayer.cs:51-86` |
| `WorldBootstrap.OnDamageApplied` | `PcCombatEffectPlayer.ShowImpact` | plays `attack.EFT` normal/crit hit VFX | `Assets/Scripts/Combat/WorldBootstrap.cs:2062`; `Assets/Scripts/Combat/PcCombatEffectPlayer.cs:49-54` |
| `PcCombatEffectsBuilder.Build` | `ShaiyaEftReader.Parse` | converts `.EFT` (rejects `0xd4 != 0 \|\| 0xd8 != 0`) into `PcCombatEffectCatalog` | `Assets/Editor/World/PcCombatEffectsBuilder.cs:18-46,87-99` |
| `PcWeaponGlowBuilder.Build` | `ShaiyaSeffReader.Parse` | converts `Weapon.Seff` records `1..90` (`blend == 0` only) into `PcWeaponGlowCatalog` | `Assets/Editor/World/PcWeaponGlowBuilder.cs:16-61` |
| `dev_server.py` | `world.py` | dispatches login/enter/move/cast/respawn; sends initial `InventoryUpdate` & drops | `tools/DevServer/dev_server.py:404-436`; `tools/DevServer/world.py:845-891` |

## 3. Callers That Must Keep Working

| Changed node | Caller | Evidence |
| --- | --- | --- |
| `GameClient` | `NetworkSessionManager`, `CharacterSelectScreen`, `WorldBootstrap`, `DeathController`, `NetFixture`, `SessionManagerWiringTests`, `PcWeaponGlowFlowTests` | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs:38,131,221,233`; `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:76,267,508,813`; `Assets/Scripts/Combat/WorldBootstrap.cs:69,515,2210,2214`; `Assets/Scripts/Combat/DeathController.cs:63`; `Assets/Tests/PlayMode/Network/NetFixture.cs:22,38,44,78` |
| `PlayerState` / `IPlayerStateProvider` | `ServerPlayerStateProvider`, `NetworkSessionManager`, `CharacterSheetCard`, `InventoryCard`, `StatusHud`, `MountRideController`, `StateBridgeTests` | `Assets/Scripts/Network/State/ServerPlayerStateProvider.cs:13`; `Assets/Scripts/UI/Screens/NetworkSessionManager.cs:34,116`; `Assets/Scripts/UI/Cards/CharacterSheetCard.cs:104-160`; `Assets/Scripts/UI/Cards/InventoryCard.cs:89-148`; `Assets/Scripts/Combat/MountRideController.cs:21`; `Assets/Tests/PlayMode/Network/StateBridgeTests.cs:15,45` |
| `ShaiyaPcInventoryModal` | `ShaiyaPcHudStyler.StyleMenuButtons`, `ShaiyaPcHudStyler.Reset`, `PcInventoryModalBuilder`, `PcInventoryModalTests` | `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:881,1206`; `Assets/Editor/World/PcInventoryModalBuilder.cs:93,301`; `Assets/Tests/PlayMode/Combat/PcInventoryModalTests.cs:91,106,128` |
| `PcCombatEffectPlayer` | `WorldBootstrap`, `WorldMountPresenter`, `PcCombatEffectsBuilder.CapturePreview`, `PcCombatEffectsTests`, `SpearImpactFlowTests` | `Assets/Scripts/Combat/WorldBootstrap.cs:123,823,2062`; `Assets/Scripts/Combat/WorldMountPresenter.cs:26,248,407`; `Assets/Editor/World/PcCombatEffectsBuilder.cs:65`; `Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs:35,83,105,188`; `Assets/Tests/PlayMode/Combat/SpearImpactFlowTests.cs:50` |
| `PcWeaponGlowPlayer` | `WorldBootstrap`, `CharacterDaisPreview`, `PcWeaponGlowTests`, `PcWeaponGlowFlowTests`, `CharacterDaisPreviewTests` | `Assets/Scripts/Combat/WorldBootstrap.cs:125,841`; `Assets/Scripts/UI/Screens/CharacterDaisPreview.cs:74,186,278`; `Assets/Tests/EditMode/Combat/PcWeaponGlowTests.cs:96,140`; `Assets/Tests/PlayMode/Combat/PcWeaponGlowFlowTests.cs:45,77`; `Assets/Tests/EditMode/UI/CharacterDaisPreviewTests.cs:91,115` |
