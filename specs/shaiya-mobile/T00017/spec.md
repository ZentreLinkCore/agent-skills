# Feature Specification — Character Select Redesign (Figma 35:21)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00017 |
| Feature Name | Character Select Redesign (Figma 35:21) |
| Created Date | 2026-11-04 |
| Specification Version | 1.1 |
| Status | Draft |

---

## 1. Overview

- **What is being built:** The Character Select roster view, re-laid out to the stakeholder's design: Figma file `7x7zBTJiNFpHGxcWyUWStE`, page `35:21`, frames `CharacterSelection` (`62:21`), `EmptySelection` (`66:85`) and `Class` (`48:3`). It shows:
  - a five-slot roster column with class-themed cards and "Empty Slot" placeholders;
  - a currency bar and a name panel;
  - the selected character's 3D model on the dais;
  - the stats panel;
  - round action buttons either side of an "Enter Realm" plate.
- **Problem it solves:** Today's roster does not match the approved art direction:
  - it shows 3 slots and hides the unused ones;
  - TP and DP are separate pills;
  - the centre holds a 2D illustration;
  - the main plate reads "READY";
  - an empty account gets a popup;
  - the card frame under every character has "Empty Slot" painted in.
- **Why this feature exists:** The stakeholder asked for Character Select to match this design (2026-11-04), and players get a roster that shows how many slots they have and which character they are about to play.

---

## 2. Objective

### Main Goals

1. Arrange the authored Character Select prefabs as the Figma frames do, within the project's 48 dp / 8 dp touch rules (`mobile-game.md` §2.B).
2. Show five roster slots in every state; unused positions show an "Empty Slot" card; an empty account gets the same screen, with no popup.
3. Show the selected character's 3D model standing on the dais.
4. Keep every character value live (the server's, or `CharacterProfile.Placeholder`), using art with no sample values painted in (D-03, Q-01).
5. Keep a way back to server selection and a status line (D-01).

### Expected Outcome

- **Returning player:** sees their characters in the first slots of a five-slot column with "Empty Slot" cards below, the selected character's model on the dais, its name, TP / DP and stats beside it, and a gold "Enter Realm" plate between the round action buttons.
- **Empty account:** sees the same screen with five "Empty Slot" cards, an empty dais and a bronze, disabled "Enter Realm".
- **Back:** a Back button in the top-right corner returns to server selection.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | The roster column shows five slot positions whatever the character count | 5 positions with 0, 1, 3, 5 and 6 characters | AC-01 – AC-04 |
| SC-02 | No image on the screen paints a character value | 0 painted values once Q-01's art is in (until then, only stand-ins without values) | AC-21, MT-01 |
| SC-03 | Every interactive control meets 48 dp, with 8 dp between neighbours | `ScreenTouchTargetTests.CharacterSelectScreen_EveryControlMeetsTheTouchMinimum` green (it fails today on the 40 dp Back button) | AC-17 |
| SC-04 | The dais model costs nothing while hidden, and nothing per frame while shown | The preview camera is disabled outside the roster; 0 B GC across 120 frames while shown | AC-12, AC-13, AC-22 |
| SC-05 | The screen reads as the design | MT-01 and MT-02 side by side with frames `62:21` and `66:85` at 1920 × 1080, differing only by D-05's touch-size changes | MT-01, MT-02 |

---

## 3. Background and Motivation

- **Current limitation:** `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (T00005 editor-first refactor) holds:
  - `CharacterSelection`: `Logo`, `CharacterPreview` (an `Image` of the 2D painting `TA_2D_Character_Preview_Warrior`), `CharacterInformation` (TP / DP pills, name card, Combat Power / Mode pills, guild, attributes and combat cards), `RosterSlots` (`maxSlots` 3, spawning `CharacterSlot.prefab`), `CharacterActions` (Create, Change Faction, READY, Delete, Settings) and `BackBtn` (120 × 105 units = 45.7 × 40 dp, failing `ScreenTouchTargetTests`);
  - `EmptyRosterPopup`.
  
  Each slot's frame is `TA_2D_CharacterSlot_Card_Blank_HD`, which has "Empty Slot" painted in its centre (both copies, md5 `95e4dd3a…`).
- **Business or technical reason:** Stakeholder request, 2026-11-04 ("himoa daw siya ingon ani"), with the Figma link above.
- **Why this solution is needed:** The layout is authored in prefabs (T00005 D-16), so the redesign is mostly a prefab re-layout. It needs code only where behaviour changes: five slots, the empty-account screen, the "Enter Realm" state and the 3D dais. The design's art paints sample values ("TP: 432 / DP: 0", "Name: JL", "Level: 70 · Fighter · 7d 9h · AH"), so it is used only in text-free form (D-03).

---

## 4. Scope

### Included

- **Re-layout.** `CharacterSelectionUI.prefab` and its nested `CharacterInformation.prefab`, `CharacterActions.prefab` and `CharacterSlot.prefab`, per §8 Layout.
- **Roster column (FR-01, FR-02).** Five slot positions: five authored "Empty Slot" cards, with spawned character slots on top.
- **Currency bar (FR-03).** One bar replaces the two TP / DP pills.
- **Name panel (FR-03).** It replaces the name card, with rank stars hidden while no rank is known.
- **Stats panel (FR-04).** Laid out in the design's panel rectangle; its labels follow the design; hidden when no character is selected.
- **Dais (FR-05).** The selected character's 3D model, rendered through a preview rig into a `RawImage` that replaces the 2D painting.
- **Action row (FR-06).** Create, Change Faction, **Enter Realm**, Delete, Settings, with Enter Realm gold and enabled when a character is selected and bronze and disabled when none is.
- **Back and status line (FR-07),** restyled and moved.
- **Empty account (FR-08).** The same screen, with `EmptyRosterPopup` retired.
- **Render layer.** A new `CharacterPreview` render layer.
- **Text-free art (FR-09, Q-01).** Swapped in when the designer delivers it.

### Not Included

- **What Create and Delete do** — T00007 (spec v1.1 FR-01, FR-05). This ticket authors the two buttons; until T00007 is merged they stay disabled, as today.
- **A model and class card per character** — the character list carries only `Id`, `Name`, `Level` (`Assets/Scripts/Network/PacketSerializer.cs:15-19`). Class and race arrive with a protocol change (T00007 A-04 / Q-03), not here.
- **The actions behind Change Faction, Settings, Change Name, Title, Name Color, Guild Info, Equipment, Member and View Detailed Stats** — no server call exists. Each is drawn and does nothing (FR-06, D-07). Change Faction is wired later by T00018.
- **Server values for TP, DP, combat stats, guild and rank stars** — `RosterOnlyProfileProvider` supplies placeholders until a stats packet exists.
- **Tapping an "Empty Slot" card** — the design gives it no action; creation starts from Create (T00007).
- **Rotating the model by drag, or swapping its animation** — not in the design.
- **Server selection's look** — unchanged.
- **Pixel-identical art before Q-01 is answered** — stand-ins without sample values are used until then (D-03).
- **Moving failures into toasts** — T00015.

---

## 5. User Flow

### Flow 1 — View the roster and enter the world (Player, 1 or more characters)

**Entry point:** Character Select, after a realm is entered (T00005 Flow 1 step 4).

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | — | `ShowCharacters` lays out up to 5 character slots over the 5 "Empty Slot" cards, selects the first character, binds its name, TP / DP and stats, and shows the dais model | The column shows the characters first and "Empty Slot" cards after them; the model stands on the dais; "Enter Realm" is gold; the status line reads "{realm} — select a character" |
| 2 | Taps another character's slot | The selection moves; the name panel and stats rebind | The tapped slot shows the selected cue (A-06); the model stays the default model (A-03) |
| 3 | Taps **Enter Realm** | `EnterAsync` runs (T00005, unchanged) | The status line reads "Entering world..."; the world scene loads |
| 4 | Taps **Back** | `ShowServers` runs (T00005, unchanged) | Server selection shows; the dais model and its camera are off |

**Failure paths:**

- Step 1, when the account has more than 5 characters: the first 5 are shown → the status line reads "Showing 5 of {N} characters".
- Step 3, when entering the world fails: T00005's existing handling, and T00015's toast once that ticket lands → the status line returns to its previous text.
- Step 1, when the dais model cannot be rendered (no GPU, or the model fails to load): the `RawImage` is hidden → the roster stays usable (EC-04).

### Flow 2 — Enter Character Select with an empty account (Player, 0 characters)

**Entry point:** Character Select, after a realm with no characters is entered.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | — | `ShowCharacters` with 0 entries keeps the roster layout, spawns no slot, hides the stats panel and the dais model, and disables Enter Realm | Five "Empty Slot" cards; an empty dais; a bronze "Enter Realm"; the name panel and currency bar show placeholders; the status line reads "No characters"; no popup |
| 2 | Taps **Back** | `ShowServers` | Server selection shows |
| 3 | Taps **Create** | T00007 FR-01 (v1.1); disabled until T00007 is merged | The creation scene opens once T00007 is in |

**Failure paths:**

- Step 1, when the player taps the disabled Enter Realm: nothing is sent → exactly zero character-enter requests (EC-02).

### Flow 3 — Leave and return to the roster (Player)

**Entry point:** the roster (Flow 1).

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps **Back** | The preview camera and model are disabled | No render cost while the server list shows |
| 2 | Enters the realm again | `ShowCharacters` rebuilds the slots, and the preview is enabled for the selected character | The same five positions, with no slot left over from the first visit |

**Failure paths:**

- Step 2, when the character list changed between visits: the slots reflect the new list → no stale card remains (EC-03).

---

## 6. Functional Requirements

### FR-01 — Five-slot roster column

- **Requirement ID:** FR-01
- **Description:** The roster column must always present five slot positions.
- **Expected Behavior:**
  - **Placeholders.** The column holds five authored "Empty Slot" cards.
  - **Characters.** `ShowCharacters` spawns one `CharacterSlot` per character, up to `CharacterSelectionView.MaxSlots` = 5, in list order, laid out over positions 1…n. Positions n+1…5 keep showing their "Empty Slot" card.
  - **Selection.** The first character is selected.
  - **More than five.** With more than 5 characters, the first 5 are shown, and the status line reads `"Showing 5 of {N} characters"`.
  - **Not interactive.** An "Empty Slot" card has no `Button` and no raycast target.
- **Verified by:** AC-01, AC-02, AC-03, AC-04

### FR-02 — Character slot card

- **Requirement ID:** FR-02
- **Description:** Each character's slot must show its class card and its live values.
- **Expected Behavior:**
  - **Art.** The card art is chosen through `CharacterSlotView`'s class-art table when `CharacterProfile.ClassName` is known, and is the neutral card otherwise (always, until the list carries class).
  - **Values.** Level, class, online time and location are live text; unknown values show `CharacterProfile.Placeholder`.
  - **Selection cue.** The selected slot keeps the existing cue: outline plus "SELECTED" badge (A-06).
- **Verified by:** AC-05, AC-21

### FR-03 — Currency bar and name panel

- **Requirement ID:** FR-03
- **Description:** The column's head must show the selected character's TP / DP and name.
- **Expected Behavior:**
  - **Currency bar.** One bar shows `"TP: {Tp}"` and `"DP: {Dp}"` from `CharacterProfile`; `null` shows `CharacterProfile.Placeholder`.
  - **Name panel.** It shows `"Name: {Name}"` and `"Title: {Placeholder}"`.
  - **Rank stars.** Hidden while no rank is known; `CharacterProfile` has no rank-star field today.
  - **No character selected.** Every value shows its placeholder, and the name reads `"Name: {Placeholder}"`.
- **Verified by:** AC-06, AC-07

### FR-04 — Stats panel

- **Requirement ID:** FR-04
- **Description:** The stats panel must sit where the design puts it and show the selected character's stats.
- **Expected Behavior:**
  - **Values.** The same values and formats `CharacterInformationView.BindStats` produces today (Combat Power, Mode, guild, the six attributes, the HP / MP / SP bars, PvP and combat ratings).
  - **Action labels.** `Guild Info`, `Equipment`, `Member` (was `Inspect`) and `VIEW DETAILED STATS`, drawn as art with no `Button` (D-07).
  - **Visibility.** Hidden when no character is selected (Flow 2).
- **Verified by:** AC-08, AC-09

### FR-05 — The selected character's model on the dais

- **Requirement ID:** FR-05
- **Description:** The dais must show the selected character's 3D model.
- **Expected Behavior:**
  - **Rig.** A preview rig authored in `CharacterSelect.unity` — a camera, a light and an instance of `Assets/Art/Generated/Prefabs/Human.prefab`, all on layer `CharacterPreview` — renders into a 512 × 1024 `RenderTexture`. A `RawImage` at the dais shows that texture.
  - **When it shows.** The rig and the `RawImage` are active only while a character is selected on the roster.
  - **When it is off.** In server selection, with an empty account, and in any state with no selection, the camera is disabled and the `RawImage` hidden.
  - **No per-character model yet.** Every character shows the default model (A-03) until the list carries class and race.
- **Verified by:** AC-10, AC-11, AC-12, AC-13

### FR-06 — Action row

- **Requirement ID:** FR-06
- **Description:** The row under the dais must hold the design's five controls.
- **Expected Behavior:**
  - **Order.** Left to right: Create, Change Faction, Enter Realm, Delete, Settings, symmetric about Enter Realm.
  - **Enter Realm.** Labelled `"Enter Realm"`. Interactable, on the gold plate (`TA_2D_Btn_Gold_Ready`), when a character is selected; non-interactable, on the bronze plate (`TA_2D_Btn_Bronze_Pressed`), when none is. A tap calls `EnterAsync` for the selected character (T00005, unchanged).
  - **Create and Delete.** Their actions are T00007's, and both stay non-interactable until T00007 wires them.
  - **Change Faction and Settings.** Non-interactable.
- **Verified by:** AC-14, AC-15

### FR-07 — Back and status line

- **Requirement ID:** FR-07
- **Description:** The roster must keep its way back and its status line.
- **Expected Behavior:**
  - **Back.** At least 48 × 48 dp, in the top-right corner of the safe area; it calls `ShowServers`, unchanged.
  - **Status line.** A single line centred above the action row, on the `LoginScrim` plate, carrying exactly the texts it carries today: "{realm} — select a character", "Showing 5 of {N} characters", "No characters" and "Entering world...".
- **Verified by:** AC-16, AC-17

### FR-08 — Empty account without a popup

- **Requirement ID:** FR-08
- **Description:** An account with no characters must get the roster screen, not a popup.
- **Expected Behavior:**
  - **Screen.** `ShowCharacters` with 0 entries shows the roster layout: five "Empty Slot" cards, the stats panel hidden, the dais off, Enter Realm non-interactable on the bronze plate, and the status line reading "No characters".
  - **Popup retired.** `EmptyRosterPopup` is no longer part of the screen.
- **Verified by:** AC-18, AC-19

### FR-09 — Art without sample values

- **Requirement ID:** FR-09
- **Description:** No image on the roster may paint a character value.
- **Expected Behavior:**
  - **Text-free exports.** The currency bar, name panel, six class cards, neutral card and stats panel use text-free exports of the design's art (Q-01).
  - **Stand-ins until then.** The stand-ins are art carrying no values:
    - occupied slots: `TA_2D_Roster_Card_Empty`, which paints field labels only;
    - name panel: `TA_2D_Roster_HeaderCard_Blank`;
    - stats panel: the current `*_Blank` cards;
    - currency bar: a blank strip.
  - **Banned art.** `TA_2D_Currency_Bar`, `TA_2D_Currency_IconsOnly`, `TA_2D_Header_Panel`, `TA_2D_Roster_Card_{Archer,Fighter,Fighter1,Fighter2,Defender,Ranger,Mage,Priest}`, `TA_2D_CharacterStats_Panel_Full` and `TA_2D_CharacterSlot_Card_Blank_HD` are not referenced by any Character Select prefab.
- **Verified by:** AC-20, AC-21

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | No fabricated character data on screen: values are the server's or `CharacterProfile.Placeholder`, and no art paints one (FR-09) | 0 banned sprites referenced (AC-20) |
| NFR-02 | Performance | The dais costs a render only while visible, and nothing per frame in managed memory. Database, caching and paging: N/A, because the screen reads only the existing character list | Camera disabled outside the roster; 0 B GC across 120 frames; `RenderTexture` 512 × 1024, created once |
| NFR-03 | Scalability | Repeated visits do not accumulate objects | After 20 Back / re-enter cycles: exactly `min(N, 5)` `CharacterSlotView` and exactly 1 model instance |
| NFR-04 | Maintainability | The layout lives in prefabs and the scene (T00005 D-16). Q-01's art arrives as sprite assignments in the prefabs, with no code change | `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` green |
| NFR-05 | Reliability | The roster works whether or not the dais can render | No exception and an interactive roster with the model missing or no GPU (`SystemInfo.graphicsDeviceType == Null`) |
| NFR-06 | Accessibility | Touch: every interactive control ≥ 48 dp and ≥ 8 dp from its neighbours (`mobile-game.md` §2.B). Text: live labels on dark plates | `ScreenTouchTargetTests` green for Character Select |

---

## 8. Technical Design

### Architecture

- **Where it fits:** `shaiya-mobile/`, assembly `UI.Screens` (`Assets/Scripts/UI/Screens/`), the `CharacterSelect` scene and its prefabs.
- **Pattern followed:** Editor-authored prefabs bound through `[SerializeField]`, with only server-driven content spawned (T00005 D-16) — reference: `Assets/Scripts/UI/Screens/CharacterSelectionView.cs` with `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab`.

| Component | Status | Path |
| --- | --- | --- |
| `CharacterSelectionUI.prefab` | Extended | `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` |
| `CharacterSlot.prefab` | Extended | `Assets/Prefabs/UI/CharacterSelect/CharacterSlot.prefab` |
| `CharacterInformation.prefab` | Extended | `Assets/Prefabs/UI/CharacterSelect/CharacterInformation.prefab` |
| `CharacterActions.prefab` | Extended | `Assets/Prefabs/UI/CharacterSelect/CharacterActions.prefab` |
| `EmptyRosterPopup.prefab` | Retired (deleted) | `Assets/Prefabs/UI/CharacterSelect/EmptyRosterPopup.prefab` |
| `CharacterSelect.unity` | Extended | `Assets/Scenes/CharacterSelect.unity` (the preview rig) |
| `CharacterSelectScreen` | Extended | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` |
| `CharacterSelectionView` | Extended | `Assets/Scripts/UI/Screens/CharacterSelectionView.cs` |
| `CharacterInformationView` | Extended | `Assets/Scripts/UI/Screens/CharacterInformationView.cs` |
| `CharacterActionsView` | Reused | `Assets/Scripts/UI/Screens/CharacterActionsView.cs` |
| `CharacterSlotView` | Reused | `Assets/Scripts/UI/Screens/CharacterSlotView.cs` (class-art table) |
| `PlateButton` | Reused | `Assets/Scripts/UI/Screens/PlateButton.cs` (gold / bronze Enter Realm) |
| `CharacterDaisPreview` **(new)** | New | `Assets/Scripts/UI/Screens/CharacterDaisPreview.cs` |
| `CharacterPreview.renderTexture` **(new)** | New | `Assets/UI/Screens/CharacterPreview.renderTexture` |
| `Human.prefab` | Reused | `Assets/Art/Generated/Prefabs/Human.prefab` (has an `Animator` with a controller) |
| Layer `CharacterPreview` **(new)** | New | `ProjectSettings/TagManager.asset` (user layer 8) |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `CharacterSelectionView` | `CharacterSelectionView.cs` | Extended | `maxSlots` authored 5. The five "Empty Slot" cards are authored children of an `EmptySlots` column under `RosterSlots`'s layout; spawned slots go into `RosterSlots`, which uses the same layout settings (D-06). + `[SerializeField] RectTransform statsPanel` and `[SerializeField] CharacterDaisPreview? preview` |
| `CharacterDaisPreview` **(new)** | `CharacterDaisPreview.cs` | New | `[SerializeField] Camera previewCamera`, `GameObject model`, `RawImage display`. `Show()` enables the camera, the model and the `RawImage`; `Hide()` disables all three. `Show()` keeps the image hidden when `SystemInfo.graphicsDeviceType == Null` or the model is missing |
| `CharacterInformationView` | `CharacterInformationView.cs` | Extended | − `changeName`, `changeTitle`, `nameColor`, `guildInfo`, `equipment`, `inspect`, `detailedStats` (they become art, D-07); + `[SerializeField] GameObject rankStars` (kept inactive while no rank is known) |
| `CharacterSelectScreen` | `CharacterSelectScreen.cs` | Extended | `ShowCharacters`: 0 entries → FR-08, with no `emptyRosterPopup`. Enter Realm state + `PlateButton.Sync`. Stats panel and preview visibility. `ShowServers` calls `preview.Hide()`. − `emptyRosterPopup` |
| `CharacterActions.prefab` | — | Extended | `ReadyButton` label `"Enter Realm"`; + `PlateButton` (`idlePlate` = `TA_2D_Btn_Bronze_Pressed`, `activePlate` = `TA_2D_Btn_Gold_Ready`) |
| `CharacterSelect.unity` | — | Extended | The `CharacterPreviewRig` root: camera (target `CharacterPreview.renderTexture`, culling mask `CharacterPreview`, clear `Solid Color` RGBA (0,0,0,0), post-processing off), a directional light (culling mask `CharacterPreview`), and a `Human.prefab` instance on layer `CharacterPreview`, all inactive. Placed at (0, −1000, 0), away from the main camera. `CharacterSelectScreen.preview` is wired in the scene |

**Layout** (canvas units; 1920 × 1080 reference; origin at the canvas centre; the design is scaled by 1920 / 2434 = 0.78883; D-05's touch sizes win over the design's)

| Element | Position and size | Design source |
| --- | --- | --- |
| Logo | Unchanged: (0, 436), 380 × 160, preserve aspect | `46:5` |
| Roster column | Left edge x = −827; top 60 below the safe area's top; width 437 (126 × the card art's 649 : 187 aspect) | Side Pannel `58:2` |
| Currency bar | Column head, 437 × 33 | `48:4` |
| Name panel | 10 below the bar, 437 × 158; name and title labels live; rank stars left of the title | Header `84:5` |
| Slots | 10 below the panel; five cards 437 × 126, 23 apart (8 dp + 2) | slot `84:4` |
| Stats panel | Left edge x = 355; top y = 383; 547 × 816 | `86:26` |
| Back | Top-right of the safe area, 126 × 126 (48 dp), 21 from both edges | — (D-01, D-05) |
| Dais `RawImage` | Centre (16, −73), 317 × 634 | Fighter `66:52` |
| Action row | Centre y = −456. Enter Realm 423 × 126 at x = 0; circles 126 × 126, 23 apart, symmetric | `84:3`, `46:6` – `46:9` |
| Status line | Centred, 600 × 44, its bottom 10 above the action row | — (D-01) |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| Spawned slots | `CharacterSelectionView` | `IReadOnlyList<CharacterSlotView>`, count `min(N, 5)` | `ShowSlots` / `ClearSlots` |
| Selected character | `CharacterSelectScreen` | `uint?` (existing `_selectedCharacterId`) | `SelectCharacter`; `null` with 0 characters |
| Preview on / off | `CharacterDaisPreview` | camera, model and image `enabled` / `active` | `Show` when a character is selected; `Hide` in server selection and with 0 characters |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Realm entered | `GameClient.RequestCharacterListAsync` (T00005, unchanged) | "Entering server..." | Roster per FR-01 – FR-05 | T00005 / T00015 handling, unchanged |
| Tap Enter Realm | `GameClient.EnterCharacterAsync` (T00005, unchanged) | "Entering world..." | World scene | T00005 / T00015 handling; status line restored |

### Backend

**Endpoints**

None. No packet, opcode or client API changes.

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| N/A — no backend class | — | — | — |

**Request / response contract** — N/A: no endpoint.

**Processing logic**

1. N/A — client presentation only.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| N/A — no data stored | — | — |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| N/A | — | — | — | — | — |

**Relationships:** N/A.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| N/A | — | — |

**Data backfill / seed:** N/A.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| Figma (design source, not a runtime service) | Text-free art exports (Q-01) | Designer export | — | — | Stand-ins stay (FR-09) |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | The roster with 0 characters | It is shown | 5 "Empty Slot" cards are active; 0 `CharacterSlotView` exist |
| AC-02 | FR-01 | 3 characters | `ShowCharacters` | 3 `CharacterSlotView` at positions 1–3, each with the same rect as the "Empty Slot" card beneath it (± 1 unit); 5 "Empty Slot" cards exist |
| AC-03 | FR-01 | 6 characters | `ShowCharacters` | 5 `CharacterSlotView`; status line = "Showing 5 of 6 characters" |
| AC-04 | FR-01 | The roster | The "Empty Slot" cards are inspected | None has a `Selectable`, and every `Graphic` on them has `raycastTarget` = `false` |
| AC-05 | FR-02 | A character "Hero", level 80, class unknown | `ShowCharacters` | Its slot reads "Level: 80"; class, online time and location show `CharacterProfile.Placeholder`; the card sprite is the neutral card |
| AC-06 | FR-03 | "Hero" selected; TP and DP unknown | `ShowCharacters` | Name panel text = "Name: Hero"; currency texts = "TP: —" and "DP: —" (`CharacterProfile.Placeholder`); rank stars inactive |
| AC-07 | FR-03 | 0 characters | `ShowCharacters` | Name text = "Name: —"; currency texts = "TP: —" and "DP: —" |
| AC-08 | FR-04 | "Hero" selected | `ShowCharacters` | The stats panel is active; its labels equal `CharacterInformationView.BindStats`'s output for Hero; the panel holds no `Button` |
| AC-09 | FR-04 | 0 characters | `ShowCharacters` | The stats panel is inactive |
| AC-10 | FR-05 | "Hero" selected | `ShowCharacters` | `previewCamera.enabled` = `true`; `display` active with texture = `CharacterPreview.renderTexture`; `model` active on layer `CharacterPreview` |
| AC-11 | FR-05 | 0 characters | `ShowCharacters` | `previewCamera.enabled` = `false`; `display` inactive |
| AC-12 | FR-05, NFR-02 | The roster with "Hero" shown | `ShowServers` (Back) | `previewCamera.enabled` = `false`; `display` inactive |
| AC-13 | FR-05, NFR-03 | — | 20 cycles of `ShowCharacters` (3 characters) → `ShowServers` | Exactly 3 `CharacterSlotView`; exactly 1 model instance under the rig |
| AC-14 | FR-06 | "Hero" selected | `ShowCharacters` | `ReadyButton` interactable, label "Enter Realm", sprite `TA_2D_Btn_Gold_Ready`; Create, Change Faction, Delete and Settings non-interactable (T00007 and T00018 not merged) |
| AC-15 | FR-06 | 0 characters | `ShowCharacters`, then `ReadyButton.onClick` invoked | `ReadyButton` non-interactable with sprite `TA_2D_Btn_Bronze_Pressed`; 0 character-enter requests sent |
| AC-16 | FR-07 | The roster | Back is clicked | The server list shows and the roster is inactive (T00005 behaviour); Back's rect is inside the safe area's top-right quadrant |
| AC-17 | FR-07, NFR-06 | The roster with 2 characters | `ScreenTouchTargetTests.CharacterSelectScreen_EveryControlMeetsTheTouchMinimum` runs | It passes: every active `Selectable` ≥ 126 × 126 units, neighbours ≥ 8 dp apart |
| AC-18 | FR-08 | 0 characters | `ShowCharacters` | No `PopupController` exists under `CharacterSelectionUI`; status line = "No characters" |
| AC-19 | FR-08 | The project | `Assets/Prefabs/UI/CharacterSelect/` is listed | `EmptyRosterPopup.prefab` does not exist, and no prefab or scene references its GUID |
| AC-20 | FR-09, NFR-01 | The Character Select prefabs and scene | Every `Image.sprite` is listed | None is one of the banned sprites in FR-09 |
| AC-21 | FR-09, FR-02 | Q-01's text-free art delivered | The art is assigned | Currency bar, name panel, the six class cards, the neutral card and the stats panel use the delivered assets, and AC-20 still holds |
| AC-22 | NFR-02 | "Hero" shown, preview on | 120 frames run | The stage's per-frame work satisfies `Is.Not.AllocatingGCMemory()` |
| AC-23 | NFR-05 | `display` set while `SystemInfo.graphicsDeviceType == Null` (batch mode), or `model` unassigned | `ShowCharacters` with "Hero" | No exception; `display` inactive; slots, name and Enter Realm work as in AC-14 |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | More characters than slots | First 5 shown; "Showing 5 of {N} characters" | AC-03 |
| EC-02 | Empty data | 0 characters | Roster layout, no popup, Enter Realm disabled, no request on tap | AC-01, AC-15, AC-18 |
| EC-03 | Unexpected behavior | The list changes between visits; repeated Back / re-enter | Slots rebuilt from the new list; no leftovers; one model instance | AC-13 |
| EC-04 | Failure | No GPU, or the model missing | Dais hidden, roster usable, no exception | AC-23 |
| EC-05 | Permission | Create / Delete tapped before T00007 lands | Non-interactable; nothing happens | AC-14 |
| EC-06 | Unexpected behavior | Back tapped while entering the world | T00005's `_busy` lock, unchanged | AC-16 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `ScreenPrefabTests` (EditMode) | `EmptyRosterPopup` gone and unreferenced; 5 authored "Empty Slot" cards; no banned sprite; the `CharacterPreview` layer exists; the rig camera targets the render texture and culls that layer | AC-04, AC-19, AC-20 |
| `CharacterSelectionLayoutTests` (EditMode) | `MaxSlots` = 5; stats panel holds no `Button`; layout inside the canvas; action row symmetric | AC-08, AC-14 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `CharacterSelectRedesignTests` (PlayMode) **(new)** | `ScreenPrefabs.Mount<CharacterSelectScreen>` with the stage wired to a test rig, and the real `CharacterSelect` scene | Slot counts for 0 / 3 / 6; placeholders; Enter Realm states; preview on and off; 20 cycles; no exception without a GPU | AC-01 – AC-03, AC-05 – AC-15, AC-18, AC-22, AC-23 |
| `ScreenTouchTargetTests` (PlayMode) | Existing | Character Select passes | AC-17 |
| `ScreenPrefabRuntimeTests` (PlayMode) | Existing; `TheCharacterSelectScene_SwitchesItsAuthoredBackdrop` extended | Back works; nothing overwritten | AC-16 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Editor Play Mode, demo server with 3 characters | Enter the realm; compare with Figma `62:21` | Same arrangement; differences limited to D-05's sizes and Q-01's pending art | SC-05, AC-21 |
| MT-02 | Demo server with 0 characters | Enter the realm; compare with Figma `66:85` | Same arrangement: five empty slots, empty dais, bronze Enter Realm, no popup | SC-05 |
| MT-03 | A notched phone, landscape | Open the roster | Column, Back and stats inside the safe area; the model visible on the dais | AC-16, AC-17 |

**Test command:** `/Applications/Unity/Hub/Editor/6000.6.7f1/Unity.app/Contents/MacOS/Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode -testResults <file>`, then `-testPlatform PlayMode`.

---

## 13. Security Considerations

### Authentication

- No change; the roster appears only after T00005's authenticated server entry.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Player | Select a character, enter the realm, go back | N/A |
| Player (before T00007) | — | Create / Delete non-interactable |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| Character list | As received (T00005 §13); count capped at 5 for display | "Showing 5 of {N} characters" |

### Data Protection

- **Sensitive fields:** none shown; the session token is never on this screen.
- **Exposure rules:** no art or text may present a value the server did not send (FR-09, NFR-01).
- **Write protection:** N/A — the screen writes nothing.

### API Security

- **Object access (IDOR):** N/A — the enter request uses a character id from the server's own list (T00005).
- **Mass assignment:** N/A.
- **Rate limits:** One request in flight at a time (T00005 code-review v1 #2), unchanged.

---

## 14. Implementation Notes

- **Conventions to follow:** `conditional/mobile-game.md` §2.B (Prefab-First, 48 dp, 8 dp, safe area); T00005 spec §14 **UI architecture** (D-16); `conditional/ui-design.md` §1 (follow the existing design system: `CardPalette`, `CanvasMetrics`, `PlateButton`); `conditional/code-quality.md`; `conditional/testing.md`.
- **Do not change:**
  - `Assets/Scripts/Network/**`;
  - the server-selection half of the screen;
  - `LoginScreen` and its prefabs;
  - T00007's creation scene and packets;
  - the design's banned sprites (FR-09), which are kept in the project but not referenced;
  - `ROADMAP.md`.
- **Known pitfalls:**
  - **Transparent background.** URP keeps the `RenderTexture`'s alpha only when the preview camera clears to a colour with alpha 0 and post-processing is off; otherwise the model sits on a black rectangle.
  - **Canvas layering.** The overlay canvas draws over all 3D, which is why the model is shown through a `RawImage` (D-04).
  - **Two layout columns.** The "Empty Slot" column and the slot column must share layout settings, or occupied cards drift off their placeholders.
  - **Rest-pose defect.** T00004's parked animation rest-pose defect (T00007 `investigation.md`, A-05 there) can show on the dais.
  - **Authoring.** The prefabs and the scene are authored in the Editor, or by a one-shot batch script deleted after it runs (D-16).
  - **Name collision.** Never name a new class `CharacterPreviewStage`: T00007's branch already has one at that path (D-10).
- **Cross-ticket effects:**
  - **T00005:** its editor-first refactor must be committed first (A-01). FR-08 retires its `EmptyRosterPopup`.
  - **T00007:** spec v1.1 moves its Create / Delete entry points onto this ticket's action-row buttons (D-02); its port to the prefabs is T00007's own work.
  - **T00015:** it changes the same prefab and script. Implement T00015 and T00017 one after the other on top of each other, never in parallel branches.
  - **T00018:** faction selection after server selection. It lands after this ticket, nests its panel in `CharacterSelectionUI.prefab`, and wires Change Faction (interactable only with 0 characters).
- **Config / environment:** Layer `CharacterPreview` (user layer 8) in `ProjectSettings/TagManager.asset`. No package or define.
- **Deployment / rollback:** Ships with the client build. Rollback is a `git revert` of the T00017 merge, which restores the three-slot roster and the popup.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | T00005's editor-first refactor and the T00016 fix are committed before implementation, and T00017 branches from them | No prefab structure to re-lay out; every Frontend task stops | Unconfirmed — uncommitted on branch `T00005` (2026-11-04) |
| A-02 | An account has 5 character slots per realm, as the design draws | `maxSlots` changes; one authored value | Unconfirmed — T00007 Q-05 open |
| A-03 | The default dais model is `Human.prefab` for every character until the list carries race and class | Another prefab is assigned in the scene; no code changes | Unconfirmed |
| A-04 | The designer can export the design's art without its text layers (Q-01) | Stand-ins stay; SC-05 is met only approximately | Unconfirmed |
| A-05 | The name panel's and stats panel's actions have no function in this ticket | A function would be its own ticket, restoring a `Button` there | Stakeholder design shows no behaviour for them |
| A-06 | The selected slot keeps today's cue (outline + "SELECTED" badge); the design shows a single character and no cue | The cue is restyled in the prefab | Unconfirmed |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Keep a Back button and a status line, restyled, although the design has neither | Follow the design exactly; Back only | Owner decision, 2026-11-04. Without Back, changing realm means restarting the app; the status line carries "Entering world..." and T00007's messages |
| D-02 | The design's round Create and Delete buttons are the entry points for T00007's creation and deletion, replacing T00007's empty card, "+ Create" card and long-press | Keep T00007's entry points | Owner decision, 2026-11-04; T00007 spec v1.1 records it |
| D-03 | Art painting sample values is used only as text-free exports from the designer; text-free stand-ins until they arrive | Use the art as-is; edit the PNGs in-house | Owner decision, 2026-11-04. Painted values would show every player "TP 432", "Name JL", "Level 70" (T00005 verify v1 #7, NFR-01) |
| D-04 | The dais shows a 3D model through a preview camera rendering into a `RenderTexture` displayed by a `RawImage` in the canvas | Splitting `ScreenCanvas` into a camera-space backdrop and an overlay; camera stacking over an overlay canvas; the Figma "Fighter" render as a static image | Owner chose the 3D model (2026-11-04). The overlay canvas draws over any 3D, so the model must be in the canvas. A `RawImage` keeps the shared `ScreenCanvas` intact and lets a designer place the figure in the prefab. T00007 D-06 rejected a `RenderTexture` for a full-screen stage, which this is not |
| D-05 | The 48 dp / 8 dp rules win over the design's sizes. Slots are 126 units tall; the column starts 60 below the top margin; the action row spreads by the 8 dp gap; Back sits in the **top-right** corner | Design sizes (slots 40.6 dp, circles 31.9 dp) | `mobile-game.md` §2.B and T00005 design-review v1 #1. At 48 dp the five-slot column needs the left side's full height, so Back moves to the free top-right corner; the owner's answer placed it top-left, and this is the nearest position that fits |
| D-06 | The five "Empty Slot" cards are authored; character slots are spawned over them in an identically laid-out column | Spawning empty cards per missing slot; one mixed column | Only server-driven content is generated (T00005 D-16); placeholders are static art a designer edits |
| D-07 | Name-panel and stats-panel actions with no function are drawn as art, not as disabled buttons | Disabled `Button`s at 48 dp | They look identical, and 48 dp buttons do not fit inside the design's panels. The ticket that implements an action restores its `Button` |
| D-08 | A dedicated `CharacterPreview` layer isolates the rig | Placing the rig out of the main camera's view on `Default` | Explicit culling; the main camera never renders the model |
| D-09 | Rank stars are hidden while no rank is known | Showing the design's three stars | No data backs them (NFR-01) |
| D-10 | The dais component is named `CharacterDaisPreview`, distinct from T00007's `CharacterPreviewStage` | Reusing T00007's class; giving this one the same name | T00007's `CharacterPreviewStage` (on `origin/T00007`, `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs`) instantiates a race prefab per choice on the creation stage, which is a different job, and it is unmerged. The same name would make the two branches collide in one file. When the character list carries race (A-03), the dais can host T00007's stage to swap its model |
| D-11 | The roster column is the owner-built `CharacterSidePanel.prefab`: `TopPills` (TP / DP), `TopHeader` (name, title, rank badge) and the empty slots. It is 437 wide, every row shares one left edge, and the gaps are 23 units (8 dp is 21; 23 clears the touch-gap test's floor). Heights are each art's shape at that width: pills 33, header 158, slots 126 (48 dp) | Rows at 327 wide; the slots letterboxed at 126 | Owner decision, 2026-11-04 ("126-tall slots, aligned"). The art is drawn with preserve-aspect, so a 649 × 187 card is exactly 126 tall at 437 wide. The labels are anchored as fractions of their art, beside the painted "TP:" / "Name:" field names, so they hold values only |
| D-12 | One empty-slot card is authored; `CharacterSidePanelView` clones it at runtime until there are `slotCount` (5). **Supersedes D-06's five authored cards** | Five authored cards | Owner decision, 2026-11-04 ("array nalang, 1 image"). Cloning an authored template is the server-row pattern (T00005 D-16) |
| D-13 | The name header's rank badge shows the character's **kill rank**: 30 ranks with thresholds from `data.sah` `Character/KillStatus.SData` (150, 300 … 3000 by 150, then 3750, 4500, 5400, 6300, 7200, 8400, 10200, 11400, 12000, 12288; the same for both factions). Insignia from `Interface/grade2.png` (Blue I–★★★ for ranks 1–15, Yellow for 16–30), held in `Assets/UI/Rank/KillRankTable.asset`. The badge is hidden while `CharacterProfile.PvpKills` is unknown (which is today: the character list carries no kills) or below rank 1. It is art, not a button. **Supersedes D-09** | A fixed badge; Blue I as a default | Owner decision, 2026-11-04 ("Kill rank, hidden until data") |
| D-14 | The character cards sit on the side column's empty slots: `Slots` holds `EmptySlots` and `CharacterSlots` in one area with identical layouts, so card *i* covers slot *i*. `CharacterSlot.prefab` is 437 × 126 on the neutral `TA_2D_Roster_Card_Empty` (class cards when the class is known), with values only beside the painted field names. `maxSlots` is 5. `CharacterPreview`, `CharacterInformation`, `RosterSlots` and **Back** leave the screen prefab, as the owner deleted them (Back is not in the design; `CharacterSelectionView.backButton` is optional). The rank badge has no authored sprite, and Name / Title are blank until bound (owner's clears, 2026-11-04) | Restoring the old parts; leaving the scene-level removals | Owner decision, 2026-11-04 ("Cards on the new empty slots"). The scene places the screen prefab whole again. The stats panel (FR-04) is not in the current layout; `CharacterSelectionView.information` is optional |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| Q-01 | Please export, without their text layers, from Figma `7x7zBTJiNFpHGxcWyUWStE`: the currency bar (`48:4`), the name panel (`48:2`), the six class cards (`68:2` – `68:7`), one neutral roster card, and the stats panel (`86:26`) | Ticket owner / designer | FR-09 final art, AC-21 (plan TASK-09) |

---

## 16. Change Log

> **Versioning**
>
> - **Minor** (UI adjustment, naming correction, validation improvement, bug fix, missing edge case, spec error correction): edit the affected sections in place and add a row under the **current** version. No new version.
> - **Major** (different feature behavior, new user flow, database redesign, breaking API change, different business requirement): increment the version (`1.0` → `1.1`), update **Specification Version** in Metadata, and record the reason, impact, and changed sections.
> - Implementation review never creates a version on its own. Findings go to §14 as a Minor change.

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-11-04 | Initial | Created specification | — | All |
| 1.0 | 2026-11-04 | Minor | Cross-ticket note: T00018 (faction selection) wires Change Faction after this ticket | No behaviour change here; Change Faction stays non-interactable in this ticket | §4, §10 AC-14 wording, §14 |
| 1.1 | 2026-11-04 | Major | Owner-built side panel adopted: D-11 (437-wide aligned column, 126-tall slots), D-12 (one cloned empty-slot card, supersedes D-06), D-13 (kill-rank badge from data.sah, hidden until kills are known; supersedes D-09) | **Reason:** the owner built the column in the Editor and chose these on 2026-11-04. **Impact:** FR-01's authored cards and FR-03's rank stars change as above. Implemented on the T00005 working tree (plan TASK-11, done); the old roster parts are resolved by D-14 | §15, §16 |
| 1.1 | 2026-11-04 | Minor | D-14: the cards sit on the empty slots, three old parts are removed, and Back is top-right; the gap is 23 | Owner decision on the scene-level removals. Corrected the same day: Back stays deleted as the owner left it, and the owner's cleared badge sprite and Name / Title text are kept | §15 |
