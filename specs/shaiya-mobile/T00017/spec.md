# Feature Specification — Character Select Redesign (Figma 35:21)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00017 |
| Feature Name | Character Select Redesign (Figma 35:21) |
| Created Date | 2026-11-04 |
| Specification Version | 1.2 |
| Status | Done |

---

## 1. Overview

- **What is being built:** The Character Select roster view, re-laid out to the stakeholder's design: Figma file `7x7zBTJiNFpHGxcWyUWStE`, page `35:21`, frames `CharacterSelection` (`62:21`), `EmptySelection` (`66:85`) and `Class` (`48:3`). It shows:
  - a ten-slot roster, shown five at a time with Prev / Next, with class-themed cards and "Empty Slot" placeholders (D-15);
  - a currency bar and a name panel, with the Change Name, Title and Name Color actions in its header (D-18);
  - the selected character's own 3D body, holding its weapon, on the dais (D-17);
  - ~~the stats panel~~ — retired with FR-04 (D-14);
  - round action buttons either side of an "Enter Realm" plate.
- **Problem it solves:** Today's roster does not match the approved art direction:
  - it shows 3 slots and hides the unused ones;
  - TP and DP are separate pills;
  - the centre holds a 2D illustration;
  - the main plate reads "READY";
  - ~~an empty account gets a popup;~~ the popup stays as the empty account's way back (D-20, v1.2);
  - the card frame under every character has "Empty Slot" painted in.
- **Why this feature exists:** The stakeholder asked for Character Select to match this design (2026-11-04), and players get a roster that shows how many slots they have and which character they are about to play.

---

## 2. Objective

### Main Goals

1. Arrange the authored Character Select prefabs as the Figma frames do. The project's 48 dp / 8 dp touch rules (`mobile-game.md` §2.B) apply, except to the controls the owner chose at their design size (D-19).
2. Show ten roster slots, five per page, in every state; unused positions show an "Empty Slot" card. An empty account gets the same roster, plus the empty-roster popup as its way back (D-20).
3. Show the selected character's own body (race, gender, class), holding its weapon, standing on the dais (D-17).
4. Keep every character value live: the server's, `CharacterProfile.Placeholder`, or 0 for unknown TP / DP (D-21). Use art with no sample values painted in: the label-only art in place (D-03, D-24).
5. Keep a status line (D-01). There is no Back on the roster (D-14); an empty account returns through its popup (D-20).

### Expected Outcome

- **Returning player:**
  - Sees their characters in the first slots, five per page with Prev / Next, and "Empty Slot" cards after them.
  - Nothing is selected until a card is tapped (D-16).
  - Once a card is tapped, the side panel shows its name, title, TP / DP and rank, its body stands on the dais holding its weapon, and "Enter Realm" turns gold with its label in the gold's highlight colour (D-22).
- **Empty account:** sees the same roster with "Empty Slot" cards, an empty dais, a bronze, disabled "Enter Realm", and the empty-roster popup, whose button returns to server selection.
- **Back:** none on the roster (D-14).

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | The roster shows ten slot positions, five per page, whatever the character count | 5 plates per page and 2 pages, with 0, 1, 3, 5, 7 and 11 characters | AC-01 – AC-04, AC-24 |
| SC-02 | No image on the screen paints a character value | 0 painted values: every sprite in use paints field names or static text only (D-24) | AC-20, AC-21 |
| SC-03 | Every interactive control meets 48 dp, with 8 dp between neighbours, except the owner's design-size controls (D-19) | `ScreenTouchTargetTests` green for Character Select, with `OwnerTouchExceptions.CharacterSelect` skipped and every name on it present | AC-17 |
| SC-04 | The dais model costs nothing while hidden, and nothing per frame while shown | The preview camera is disabled outside the roster; 0 B GC across 120 frames while shown | AC-12, AC-13, AC-22 |
| SC-05 | The screen reads as the design | MT-01 and MT-02 side by side with frames `62:21` and `66:85` at 1920 × 1080, differing only by D-05's touch-size changes, the page bar (D-15), the header actions (D-18) and the popup (D-20) | MT-01, MT-02 |

---

## 3. Background and Motivation

- **Current limitation:** `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (T00005 editor-first refactor) holds:
  - `CharacterSelection`: `Logo`, `CharacterPreview` (an `Image` of the 2D painting `TA_2D_Character_Preview_Warrior`), `CharacterInformation` (TP / DP pills, name card, Combat Power / Mode pills, guild, attributes and combat cards), `RosterSlots` (`maxSlots` 3, spawning `CharacterSlot.prefab`), `CharacterActions` (Create, Change Faction, READY, Delete, Settings) and `BackBtn` (120 × 105 units = 45.7 × 40 dp, failing `ScreenTouchTargetTests`);
  - `EmptyRosterPopup`.

  Each slot's frame is `TA_2D_CharacterSlot_Card_Blank_HD`, which has "Empty Slot" painted in its centre (both copies, md5 `95e4dd3a…`).
- **Business or technical reason:** Stakeholder request, 2026-11-04 ("himoa daw siya ingon ani"), with the Figma link above.
- **Why this solution is needed:** The layout is authored in prefabs (T00005 D-16), so the redesign is mostly a prefab re-layout. It needs code only where behaviour changes: the paged roster, the "Enter Realm" state and the 3D dais. The design's art paints sample values ("TP: 432 / DP: 0", "Name: JL", "Level: 70 · Fighter · 7d 9h · AH"), so it is used only in text-free form (D-03).

---

## 4. Scope

### Included

- **Re-layout.** `CharacterSelectionUI.prefab` with the owner-built `CharacterSidePanel.prefab` (D-11), and the nested `CharacterActions.prefab` and `CharacterSlot.prefab`, per §8 Layout.
- **Roster (FR-01, FR-02).** Ten slots in two pages of five (D-15): one authored "Empty Slot" card cloned to five plates (D-12), character cards on top of them, and a page bar with Prev / Next and the page number. Each card shows the character's class card, level, class name, online time and map (FR-02).
- **Currency bar and name panel (FR-03).** TP / DP, name, title, name colour and the kill-rank badge (D-11, D-13).
- **Header actions (FR-10).** Change Name, Title and Name Color sit in the name panel's header (D-18). What they do is T00005 FR-11.
- **Dais (FR-05).** The selected character's own body (race, gender, class group), holding its weapon, playing the select clip once and then its stance (D-17), rendered through a preview rig into a `RawImage`.
- **Action row (FR-06).** Create, Change Faction, **Enter Realm**, Delete, Settings. Enter Realm is gold, its label in the gold's highlight colour, once a character is selected, and bronze and disabled while none is (D-22).
- **Status line (FR-07).**
- **Empty account (FR-08).** The same roster, plus `EmptyRosterPopup` as its way back to server selection (D-20).
- **Render layer.** A new `CharacterPreview` render layer.
- **Art without sample values (FR-09).** The label-only art already in the prefabs (D-24; Q-01 answered).

### Not Included

- **What Create and Delete do** — T00007 (spec v1.1 FR-01, FR-05). This ticket authors the two buttons; until T00007 is merged they stay disabled, as today.
- ~~**A model and class card per character**~~ — moved into scope by v1.2 (D-17): the character list now carries race, gender, class, weapon, map, online time and kills (T00005's provisional protocol, its D-09).
- **The actions behind Change Faction and Settings** — no server call exists. Each is drawn and does nothing (FR-06, D-07). Change Faction is wired later by T00018. The stats panel's Guild Info, Equipment, Member and View Detailed Stats left with the panel (FR-04 retired).
- **What Change Name, Title and Name Color send** — T00005 FR-11 owns their popups and requests; this ticket only places them (FR-10, D-18).
- **Server values for TP, DP, combat stats and guild** — no stats packet exists. TP and DP read 0 until one does (D-21).
- **A Back button on the roster** — not in the design (D-14).
- **Tapping an "Empty Slot" card** — the design gives it no action; creation starts from Create (T00007).
- **Rotating the model by drag, or swapping its animation** — not in the design.
- **Server selection's look** — unchanged.
- **Pixel-identical Figma art** — the owner accepted the label-only art in place (D-24). Should the designer export the design's art later, it is a sprite swap (NFR-04).
- **Moving failures into toasts** — T00015.

---

## 5. User Flow

### Flow 1 — View the roster and enter the world (Player, 1 or more characters)

**Entry point:** Character Select, after a realm is entered (T00005 Flow 1 step 4).

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | — | `ShowCharacters` shows page 1: characters 1–5 on the first five plates, "Empty Slot" cards on the rest, and the page bar. Nothing is selected (D-16) | The column shows the characters first and "Empty Slot" cards after them; the name panel is blank and TP / DP read "0"; the dais is empty; "Enter Realm" is bronze and disabled; the status line reads "{realm} — select a character" |
| 2 | Taps a character's card | `SelectCharacter` binds the side panel and calls the dais for that character's race, gender, class and weapon | The card shows the selected cue (A-06); its body stands on the dais holding its weapon, plays the select clip once, then its stance (D-17); "Enter Realm" turns gold, its label in the gold's highlight colour (D-22) |
| 3 | Taps **Next** (or **Prev**) | `ShowPage` lays characters 6–10 (or 1–5) on the plates; the selection is kept | The page label reads "2 / 2" (or "1 / 2"); the dais and "Enter Realm" are unchanged; the selected cue shows on the selected character's card when its page is on screen |
| 4 | Taps **Enter Realm** | `EnterAsync` runs (T00005, unchanged) | The status line reads "Entering world..."; the world scene loads |

**Failure paths:**

- Step 1, when the account has more than 10 characters: the first 10 are reachable → the status line reads "Showing 10 of {N} characters".
- Step 4, when entering the world fails: T00005's existing handling, and T00015's toast once that ticket lands → the status line returns to its previous text.
- Step 2, when the dais cannot render (no GPU) or the race has no body: the `RawImage` is hidden → the roster stays usable (EC-04).
- Steps 2–3, while the world is being entered: the cards, the page bar and the header actions are locked (EC-06). While a T00005 FR-11 edit is in flight, its popup stays open over the roster and takes every tap (EC-06, D-25).

### Flow 2 — Enter Character Select with an empty account (Player, 0 characters)

**Entry point:** Character Select, after a realm with no characters is entered.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | — | `ShowCharacters` with 0 entries keeps the roster layout, spawns no card, hides the dais, disables Enter Realm and opens `EmptyRosterPopup` (D-20) | Five "Empty Slot" cards; an empty dais; a bronze "Enter Realm"; the name panel blank and TP / DP "0"; the status line reads "No characters"; the empty-roster popup over the roster |
| 2 | Taps the popup's button | The popup closes; `ShowServers` runs | Server selection shows; the dais camera is off |
| 3 | Taps **Create** | T00007 FR-01 (v1.1); disabled until T00007 is merged | The creation scene opens once T00007 is in |

**Failure paths:**

- Step 1, when the player taps the disabled Enter Realm: nothing is sent → exactly zero character-enter requests (EC-02).

### Flow 3 — Leave and return to the roster (Player)

**Entry point:** the empty-roster popup (Flow 2), the only way back from the roster (D-14, D-20).

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps the popup's button | `ShowServers`; the preview camera and body are disabled | No render cost while the server list shows |
| 2 | Enters a realm again | `ShowCharacters` rebuilds the cards on page 1, with nothing selected | The same ten positions, with no card left over from the first visit; the dais stays empty until a card is tapped |

**Failure paths:**

- Step 2, when the character list changed between visits: the slots reflect the new list → no stale card remains (EC-03).

---

## 6. Functional Requirements

### FR-01 — Ten-slot roster in two pages of five

- **Requirement ID:** FR-01
- **Description:** The roster must hold `CharacterSelectionView.MaxSlots` = 10 slots, shown `SlotsPerPage` = 5 at a time (D-15; v1.2, was five slots).
- **Expected Behavior:**
  - **Placeholders.** One "Empty Slot" card is authored, and `CharacterSidePanelView` clones it until the column shows `slotCount` = 5 plates (D-12).
  - **Pages.** Page *p* (0-based) shows characters *p* × 5 + 1 … *p* × 5 + 5 of the list, in list order, as `CharacterSlot` cards over plates 1…n. Plates n+1…5 keep showing their "Empty Slot" card. The roster opens on page 1.
  - **Page bar.** Under the fifth plate, at the column's width: Prev, the page label `"{page} / {pages}"` and Next, where `pages` = `CharacterSelectionView.PageCount` = 2. Prev is non-interactable on page 1 and Next on page 2.
  - **Selection.** Nothing is selected when the roster opens (D-16). A page turn keeps the selection; the selected cue shows on the selected character's card whenever its page is on screen.
  - **More than ten.** With more than 10 characters, the first 10 are reachable, and the status line reads `"Showing 10 of {N} characters"`.
  - **Not interactive.** An "Empty Slot" card has no `Button` and no raycast target.
- **Verified by:** AC-01, AC-02, AC-03, AC-04, AC-24

### FR-02 — Character slot card

- **Requirement ID:** FR-02
- **Description:** Each character's card must show its class card and its live values.
- **Expected Behavior:**
  - **Art.** The card art is chosen through `CharacterSlotView`'s class-art table from `CharacterProfile.ClassName`, and is the neutral `TA_2D_Roster_Card_Empty` when the class is unknown.
  - **Values.** Live text beside the art's painted field names (D-11):
    - level;
    - class name, in the faction's naming from `RosterFields.ClassName`: Fighter, Defender, Ranger, Archer, Mage, Priest for families 0–1, and Warrior, Guardian, Assassin, Hunter, Pagan, Oracle for families 2–3;
    - online time in its two largest units (`"{d}d {h}h"`, `"{h}h {m}m"` or `"{m}m"`);
    - map name from `MapNameTable`, or `"Map {id}"` for an id the table lacks.

    A value the list does not carry shows `CharacterProfile.Placeholder`.
  - **Selection cue.** The selected card keeps the existing cue: outline plus "SELECTED" badge (A-06).
- **Verified by:** AC-05, AC-21, AC-25

### FR-03 — Currency bar and name panel

- **Requirement ID:** FR-03
- **Description:** The column's head must show the selected character's TP / DP, name, title and rank.
- **Expected Behavior:**
  - **Currency bar.** The TP and DP values stand beside the art's painted "TP:" / "DP:" (D-11). An unknown value reads `"0"`, as the design draws it (D-21; v1.2, was `CharacterProfile.Placeholder`).
  - **Name panel.** The name and title values stand beside the art's painted "Name:" / "Title:" (D-11). The name is drawn in the character's name colour once the server has accepted one (T00005 FR-11).
  - **Rank badge.** The kill-rank insignia for `CharacterProfile.PvpKills`, hidden while kills are unknown or below rank 1 (D-13).
  - **No character selected.** TP and DP read `"0"`; the name and title are blank (D-14, D-21).
- **Verified by:** AC-06, AC-07, AC-29

### ~~FR-04 — Stats panel~~

> **Retired by verify v1 (Case 1):** D-14 took the stats panel out of the current layout (`CharacterSelectionView.information` is optional and unwired). AC-08 and AC-09 are retired with it. A later ticket that brings the panel back restores this requirement.

- **Requirement ID:** FR-04
- **Description:** The stats panel must sit where the design puts it and show the selected character's stats.
- **Expected Behavior:**
  - **Values.** The same values and formats `CharacterInformationView.BindStats` produces today (Combat Power, Mode, guild, the six attributes, the HP / MP / SP bars, PvP and combat ratings).
  - **Action labels.** `Guild Info`, `Equipment`, `Member` (was `Inspect`) and `VIEW DETAILED STATS`, drawn as art with no `Button` (D-07).
  - **Visibility.** Hidden when no character is selected (Flow 2).
- **Verified by:** AC-08, AC-09

### FR-05 — The selected character's model on the dais

- **Requirement ID:** FR-05
- **Description:** The dais must show the selected character's own 3D body, holding its weapon (D-17; v1.2, was one default model).
- **Expected Behavior:**
  - **Rig.** A preview rig authored in `CharacterSelect.unity`: a camera, a light and the dais bodies, all on layer `CharacterPreview`. It renders into `CharacterPreview.renderTexture` (1920 × 1280), shown by a `RawImage` at the dais.
  - **Bodies.** One body per race (`Family` 0–3), gender (`Sex` 0 male, 1 female) and class group: Jobs 0–1 wear the Fighter body, 2–3 the Ranger body, 4–5 the Mage body (`CharacterDaisPreview.BodyTypeFor`). Each body instances its slim `_Dais.prefab`, whose controller keeps only the select and stance states.
  - **Body choice.** `Show(family, weaponType, weaponTypeId, sex, job)` shows the matching body and deactivates every other.
    - **Fallbacks.** Without a body for that class group, the race's first body of that gender is shown, then its first body of either gender.
    - **Unknown race.** The dais hides.
  - **Weapon.** The character's weapon item (`WeaponType`, `WeaponTypeId`) through `WeaponMount` / `WeaponModelTable`. A bow or crossbow (types 13, 14) is carried in the left hand only, unmirrored, and is still the character's weapon (`ShownWeapon`). A dual weapon fills both hands, its second copy mirrored along the blade (`ShownOffHandWeapon`). Every other weapon goes in the right hand. Type 0 shows no weapon (D-23).
  - **Pose.** The body plays its race's select clip (`_019_select`) once, then its stance.
  - **When it shows.** Only after a character card is tapped (D-16).
  - **When it is off.** In server selection, with an empty account, and before any card is tapped, the camera is disabled and the `RawImage` hidden.
  - **No GPU.** With `SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null`, `Show` leaves the camera disabled and the `RawImage` inactive, and throws nothing (NFR-05).
- **Verified by:** AC-10, AC-11, AC-12, AC-13, AC-23, AC-26, AC-27

### FR-06 — Action row

- **Requirement ID:** FR-06
- **Description:** The row under the dais must hold the design's five controls.
- **Expected Behavior:**
  - **Order.** Left to right: Create, Change Faction, Enter Realm, Delete, Settings, symmetric about Enter Realm.
  - **Enter Realm.** Labelled `"ENTER REALM"`, the owner's authored text, compared trimmed (D-22), with its plate and label colour set by `PlateButton.Sync` after every change to `interactable`:

    | State | `interactable` | Plate | Label colour |
    | --- | --- | --- | --- |
    | No character selected: on arrival, with 0 characters, after `ClearSelection` | `false` | Bronze `TA_2D_Btn_Bronze_Pressed` | Unchanged from the authored dark brown, RGB (0.22, 0.13, 0.02) |
    | A character selected | `true` | Gold `TA_2D_Btn_Gold_Ready` | `CardPalette.LoginAccentBright`, RGB (1, 0.90, 0.60): the gold family's highlight |
    | A request in flight (`_busy`) | `false` | Bronze | Dark brown |

    A tap calls `EnterAsync` for the selected character (T00005, unchanged).
  - **Create and Delete.** Their actions are T00007's, and both stay non-interactable until T00007 wires them.
  - **Change Faction and Settings.** Non-interactable.
- **Verified by:** AC-14, AC-15

### FR-07 — Status line

- **Requirement ID:** FR-07
- **Description:** The roster must keep its status line.
- **Expected Behavior:**
  - ~~**Back.** At least 48 × 48 dp, in the top-right corner of the safe area; it calls `ShowServers`, unchanged.~~ Retired by verify v1 (Case 1): D-14 deleted Back. The empty account's way back is the popup (FR-08, D-20).
  - **Status line.** A single line centred above the action row, on the `LoginScrim` plate, carrying exactly these texts: "{realm} — select a character", "Showing 10 of {N} characters", "No characters" and "Entering world...".
- **Verified by:** AC-17

### FR-08 — Empty account with the empty-roster popup

- **Requirement ID:** FR-08
- **Description:** An account with no characters must get the roster screen, with the empty-roster popup as its way back (D-20; v1.2, was "without a popup").
- **Expected Behavior:**
  - **Screen.** `ShowCharacters` with 0 entries shows the roster layout: five "Empty Slot" cards, no character card, the dais off, Enter Realm non-interactable on the bronze plate, and the status line reading "No characters".
  - **Popup.** `EmptyRosterPopup` opens over the roster. Its primary button closes it and calls `ShowServers`.
  - **Leaving.** `ShowServers` closes the popup if it is still open.
- **Verified by:** AC-18, AC-19

### FR-09 — Art without sample values

- **Requirement ID:** FR-09
- **Description:** No image on the roster may paint a character value.
- **Expected Behavior:**
  - **The art in place (D-24).** Each paints field names or static text only:
    - currency bar: `TA_2D_Roster_TopPills` ("TP:" / "DP:" and their icons);
    - name panel: `TA_2D_Header_Panel`;
    - occupied slots: `TA_2D_Roster_Card_{Archer,Defender,Fighter,Mage,Priest,Ranger}` by class, and `TA_2D_Roster_Card_Empty` ("Level:", "Class:", "Online time:", "Location:") when the class is unknown;
    - empty slots: `TA_2D_CharacterSlot_Card_Empty` ("Empty Slot").
    - ~~Text-free exports from the designer (Q-01)~~ — not needed: Q-01 answered by D-24. ~~Stand-ins `TA_2D_Roster_HeaderCard_Blank` and a blank strip~~ — not in use; the art above took their place. (The stats panel left with FR-04.)
  - **Banned art.** No Character Select prefab references art that **paints a character value**.
    - **Still banned:** `TA_2D_Currency_Bar`, `TA_2D_Currency_IconsOnly`, `TA_2D_Roster_Card_{Fighter1,Fighter2}`, `TA_2D_CharacterStats_Panel_Full` and `TA_2D_CharacterSlot_Card_Blank_HD`.
    - **Allowed:** `TA_2D_Header_Panel` and `TA_2D_Roster_Card_{Archer,Defender,Fighter,Mage,Priest,Ranger}`. They were redrawn label-only in `197d7ee` (2026-11-04), and verify v1 inspected all seven: they paint field names only.
    - *(Corrected by verify v1, Case 1: the rule never changed; the list named files whose content no longer breaks it.)*
- **Verified by:** AC-20, AC-21

### FR-10 — Header actions in the name panel

- **Requirement ID:** FR-10
- **Description:** The name panel's header must hold the Change Name, Title and Name Color actions (D-18; new in v1.2).
- **Expected Behavior:**
  - **Placement.** `ChangeName`, `Title` and `NameColor` are authored children of `CharacterSidePanel.prefab`'s `TopHeader`, scale with it, and keep their design size (D-19).
  - **Wiring.** `CharacterSelectScreen.WireHeaderActions` connects them to T00005 FR-11's popups (`TextEntryPopup`, `NameColorPopup`). What they send and how a refusal shows is T00005's.
  - **State.** With no character selected, a tap opens nothing. While a request is in flight they are locked with the cards and the page bar (T00005 code-review v2 #12).
- **Verified by:** AC-28

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | No fabricated character data on screen: values are the server's or `CharacterProfile.Placeholder`, and no art paints one (FR-09). **One exception (D-21):** unknown TP / DP read `"0"`, as the design draws them | 0 banned sprites referenced (AC-20); `"0"` only in the TP / DP labels (AC-29) |
| NFR-02 | Performance | The dais costs a render only while visible, and nothing per frame in managed memory. Database, caching and paging: N/A, because the screen reads only the existing character list | Camera disabled outside the roster and before a card is tapped; 0 B GC across 120 frames; `CharacterPreview.renderTexture` 1920 × 1280, an asset, never created at runtime; bodies are the slim `_Dais.prefab`s (select and stance states only) |
| NFR-03 | Scalability | Repeated visits and page turns do not accumulate objects | After 20 re-enter cycles and page turns: exactly the page's characters as `CharacterSlotView` (`clamp(min(N, 10) − 5p, 0, 5)` on page *p*), and at most one dais body active |
| NFR-04 | Maintainability | The layout lives in prefabs and the scene (T00005 D-16). Any later art (the designer's exports, should they come; D-24) arrives as sprite assignments in the prefabs, with no code change | `ScreenPrefabTests.TheScreenScripts_BuildNoUiInCode` green |
| NFR-05 | Reliability | The roster works whether or not the dais can render | No exception and an interactive roster with the model missing or no GPU (`SystemInfo.graphicsDeviceType == Null`) |
| NFR-06 | Accessibility | Touch: every interactive control ≥ 48 dp and ≥ 8 dp from its neighbours (`mobile-game.md` §2.B), except the controls the owner kept at their design size (D-19): `OwnerTouchExceptions.CharacterSelect` = CreateButton, ChangeFactionButton, ReadyButton, DeleteButton, SettingsButton, ChangeName, Title, NameColor, CharacterSlot, PrevPage, NextPage. Text: live labels on dark plates; the gold family's highlight on the gold Enter Realm plate, 5.16:1 on its average (D-22) | `ScreenTouchTargetTests` green for Character Select |

---

## 8. Technical Design

### Architecture

- **Where it fits:** `shaiya-mobile/`, assembly `UI.Screens` (`Assets/Scripts/UI/Screens/`), the `CharacterSelect` scene and its prefabs.
- **Pattern followed:** Editor-authored prefabs bound through `[SerializeField]`, with only server-driven content spawned (T00005 D-16) — reference: `Assets/Scripts/UI/Screens/CharacterSelectionView.cs` with `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab`.

| Component | Status | Path |
| --- | --- | --- |
| `CharacterSelectionUI.prefab` | Extended | `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (`maxSlots` 10, `slotsPerPage` 5) |
| `CharacterSidePanel.prefab` | Extended | `Assets/Prefabs/UI/CharacterSelect/CharacterSidePanel.prefab` (owner-built, D-11; `slotCount` 5, page bar, header actions) |
| `CharacterSlot.prefab` | Extended | `Assets/Prefabs/UI/CharacterSelect/CharacterSlot.prefab` |
| `CharacterInformation.prefab` | Retired from the screen (file kept) | `Assets/Prefabs/UI/CharacterSelect/CharacterInformation.prefab` (D-14, FR-04 retired) |
| `CharacterActions.prefab` | Extended | `Assets/Prefabs/UI/CharacterSelect/CharacterActions.prefab` |
| `EmptyRosterPopup.prefab` | Reused (v1.2, was Retired) | `Assets/Prefabs/UI/CharacterSelect/EmptyRosterPopup.prefab` (D-20) |
| `CharacterSelect.unity` | Extended | `Assets/Scenes/CharacterSelect.unity` (the preview rig) |
| `CharacterSelectScreen` | Extended | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` |
| `CharacterSelectionView` | Extended | `Assets/Scripts/UI/Screens/CharacterSelectionView.cs` (`MaxSlots`, `SlotsPerPage`, `PageCount`) |
| `CharacterSidePanelView` | Extended | `Assets/Scripts/UI/Screens/CharacterSidePanelView.cs` (`Bind`, `ShowPage`, `ShowOccupied`) |
| `CharacterInformationView` | Reused (optional, unwired) | `Assets/Scripts/UI/Screens/CharacterInformationView.cs` |
| `CharacterActionsView` | Reused | `Assets/Scripts/UI/Screens/CharacterActionsView.cs` |
| `CharacterSlotView` | Reused | `Assets/Scripts/UI/Screens/CharacterSlotView.cs` (class-art table) |
| `RosterFields` | Reused | `Assets/Scripts/UI/Screens/RosterFields.cs` (class name, online time, map name) |
| `MapNameTable`, `KillRankTable` | Reused | `Assets/UI/Maps/MapNameTable.asset`, `Assets/UI/Rank/KillRankTable.asset` |
| `PlateButton` | Extended (v1.2) | `Assets/Scripts/UI/Screens/PlateButton.cs`: + optional `[SerializeField] TMP_Text? label`, `Color idleLabelColor`, `Color activeLabelColor`; `Sync()` also colours `label` when it is assigned (D-22). The server list's Enter button leaves `label` unassigned and is unchanged |
| `CharacterDaisPreview` **(new)** | New | `Assets/Scripts/UI/Screens/CharacterDaisPreview.cs` |
| `WeaponMount`, `WeaponModelTable` | Reused | `Assets/Scripts/UI/Screens/WeaponMount.cs`, `Assets/Art/Generated/Weapons/WeaponModelTable.asset` |
| `CharacterPreview.renderTexture` **(new)** | New | `Assets/UI/Screens/CharacterPreview.renderTexture` (1920 × 1280) |
| Dais bodies `*_Dais.prefab` | Reused | `Assets/Art/Generated/Prefabs/*_Dais.prefab` (16, generated by `Assets/Editor/AssetPipeline/DaisBodyWiring.cs`) |
| Layer `CharacterPreview` **(new)** | New | `ProjectSettings/TagManager.asset` (user layer 8) |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `CharacterSelectionView` | `CharacterSelectionView.cs` | Extended | `maxSlots` 10, `slotsPerPage` 5; `PageCount` = `max(1, ceil(maxSlots / slotsPerPage))`. `ShowSlots` spawns one page of `CharacterSlot` cards over the side panel's plates (D-14) |
| `CharacterSidePanelView` | `CharacterSidePanelView.cs` | Extended | `slotCount` 5 plates cloned from one authored card (D-12). `Bind(profile)`: TP / DP `Format(profile?.Tp ?? 0)` (D-21), name in its colour, title, rank badge. `ShowPage(page, pages)`: label `"{page + 1} / {pages}"`, Prev interactable when `page > 0`, Next when `page < pages − 1`, bar active when `pages > 1`. Exposes `PrevPageButton`, `NextPageButton`, `ChangeNameButton`, `TitleButton`, `NameColorButton` |
| `CharacterDaisPreview` **(new)** | `CharacterDaisPreview.cs` | New | `[SerializeField] Camera previewCamera`, `RawImage display`, `Body[] bodies` (Family, Sex, `BodyType`, Model, PoseState). `Show(family, weaponType, weaponTypeId, sex, job)` per FR-05; `Hide()` turns the camera, the display and every body off. `Show` returns hidden when `SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null` |
| `CharacterSelectScreen` | `CharacterSelectScreen.cs` | Extended | `ShowCharacters`: page 1, nothing selected (`ClearSelection`), Enter Realm non-interactable; 0 entries → FR-08 with `emptyRosterPopup`. `SelectCharacter` binds the side panel and calls `dais.Show`. `ShowRosterPage` for Prev / Next. `PlateButton.Sync(ready)` after every write to `ready.interactable` (`ShowCharacters`, `ClearSelection`, `SelectCharacter`, `SetRowsInteractable`). `WireHeaderActions` (FR-10). `ShowServers` hides the dais and closes the popup |
| `CharacterActions.prefab` | — | Extended | `ReadyButton` label `"ENTER REALM"` (the owner's text, `CharacterSelectionUI.prefab` override); + `PlateButton` (`idlePlate` = `TA_2D_Btn_Bronze_Pressed`, `activePlate` = `TA_2D_Btn_Gold_Ready`, `label` = the button's label, `idleLabelColor` RGB (0.22, 0.13, 0.02), `activeLabelColor` `CardPalette.LoginAccentBright`, RGB (1, 0.90, 0.60)) |
| `CharacterSelect.unity` | — | Extended | The preview rig: camera (target `CharacterPreview.renderTexture`, culling mask `CharacterPreview`, clear `Solid Color` RGBA (0,0,0,0), post-processing off), a directional light (culling mask `CharacterPreview`), and the 16 dais bodies on layer `CharacterPreview`, all inactive, away from the main camera. `CharacterSelectScreen.dais` is wired in the scene |

**Layout** (canvas units; 1920 × 1080 reference; origin at the canvas centre; the design is scaled by 1920 / 2434 = 0.78883; D-05's touch sizes win over the design's)

| Element | Position and size | Design source |
| --- | --- | --- |
| Logo | Unchanged: (0, 436), 380 × 160, preserve aspect | `46:5` |
| Roster column | Left edge x = −827; top 60 below the safe area's top; width 437 (126 × the card art's 649 : 187 aspect) | Side Pannel `58:2` |
| Currency bar | Column head, 437 × 33 | `48:4` |
| Name panel | 10 below the bar, 437 × 158; name and title labels live; the kill-rank badge (D-13) | Header `84:5` |
| Slots | 10 below the panel; five plates 437 × 126, 23 apart (8 dp + 2) | slot `84:4` |
| Page bar | Under the fifth plate, the column's width: Prev, page label, Next (D-15) | — (owner, 2026-11-06) |
| Header actions | Inside the name panel's header, at their design size (D-18, D-19) | Header `84:5` |
| ~~Stats panel~~ | Retired with FR-04 (D-14) | `86:26` |
| ~~Back~~ | Retired (D-14) | — |
| Dais `RawImage` | As the owner placed it in `CharacterSelectionUI.prefab`, showing the 1920 × 1280 texture | Fighter `66:52` |
| Action row | Centre y = −456. Enter Realm 423 × 126 at x = 0; circles 126 × 126, 23 apart, symmetric | `84:3`, `46:6` – `46:9` |
| Status line | Centred, 600 × 44, its bottom 10 above the action row | — (D-01) |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| Spawned cards | `CharacterSelectionView` | `IReadOnlyList<CharacterSlotView>`, count = the characters on the page shown, `clamp(min(N, 10) − 5p, 0, 5)` | `ShowRosterPage` / `ClearSlots` |
| Page | `CharacterSelectScreen` | `int _rosterPage`, 0 or 1 | `ShowCharacters` (0); Prev / Next |
| Selected character | `CharacterSelectScreen` | `uint?` (existing `_selectedCharacterId`) | `SelectCharacter`; `null` on arrival (D-16), with 0 characters, and after `ClearSelection` |
| Preview on / off | `CharacterDaisPreview` | camera, display and the one active body | `Show` when a card is tapped; `Hide` on arrival, in server selection and with 0 characters |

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
| ~~Figma (design source, not a runtime service)~~ | ~~Text-free art exports (Q-01)~~ | — | — | — | N/A — Q-01 answered by the art in place (D-24); no export is pending |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | The roster with 0 characters | `ShowCharacters` | 5 "Empty Slot" plates are active; 0 `CharacterSlotView` exist |
| AC-02 | FR-01, FR-05, FR-06 | 3 characters | `ShowCharacters` | 3 `CharacterSlotView` on plates 1–3, each with the same rect as its plate (± 1 unit); 5 plates exist; page label = "1 / 2", Prev non-interactable, Next interactable; no card shows the selected cue; the dais is hidden; `ReadyButton` non-interactable (D-16). *(v1.2)* |
| AC-03 | FR-01, FR-07 | 11 characters | `ShowCharacters`, then Next | Page 1 shows 5 cards (characters 1–5); after Next, 5 cards (characters 6–10); character 11 is on no page; status line = "Showing 10 of 11 characters". *(v1.2)* |
| AC-04 | FR-01 | The roster | The "Empty Slot" cards are inspected | None has a `Selectable`, and every `Graphic` on them has `raycastTarget` = `false` |
| AC-05 | FR-02 | A character "Hero", level 80, with family, job, map and online time unknown | `ShowCharacters` | Its card's level reads "80"; class, online time and location show `CharacterProfile.Placeholder`; the card sprite is `TA_2D_Roster_Card_Empty`. *(v1.2)* |
| AC-06 | FR-03 | "Hero" with TP, DP and kills unknown | Its card is tapped | The name value = "Hero" beside the painted "Name:" (D-11); TP and DP texts = "0" (D-21); the rank badge inactive (D-13). *(v1.2: was "TP: —")* |
| AC-07 | FR-03 | 0 characters, or 3 characters before any tap | `ShowCharacters` | The name and title are blank (D-14); TP and DP texts = "0" (D-21). *(v1.2)* |
| ~~AC-08~~ | ~~FR-04~~ | — | — | Retired by verify v1 (Case 1) with FR-04: the stats panel is not in the D-14 layout |
| ~~AC-09~~ | ~~FR-04~~ | — | — | Retired by verify v1 (Case 1) with FR-04 |
| AC-10 | FR-05 | "Hero" (family 0, sex 0, job 0) on the roster, a graphics device present | Its card is tapped | `previewCamera.enabled` = `true`; `display` active with texture = `CharacterPreview.renderTexture`; exactly one dais body active, on layer `CharacterPreview`. *(v1.2)* |
| AC-11 | FR-05 | 0 characters, or 3 characters before any tap | `ShowCharacters` | `previewCamera.enabled` = `false`; `display` inactive; no dais body active. *(v1.2)* |
| AC-12 | FR-05, NFR-02 | "Hero" on the dais | `ShowServers` runs | `previewCamera.enabled` = `false`; `display` inactive. *(v1.2: Back retired)* |
| AC-13 | FR-05, NFR-03 | — | 20 cycles of `ShowCharacters` (3 characters) → tap card 1 → `ShowServers` | Exactly 3 `CharacterSlotView`; at most one dais body active. *(v1.2)* |
| AC-14 | FR-06 | "Hero"'s card tapped | — | `ReadyButton` interactable, label text "ENTER REALM" (trimmed) with colour `CardPalette.LoginAccentBright`, RGB (1, 0.90, 0.60), sprite `TA_2D_Btn_Gold_Ready`; Create, Change Faction, Delete and Settings non-interactable (T00007 and T00018 not merged). *(v1.2: highlighted label, D-22)* |
| AC-15 | FR-06 | 0 characters, or 3 characters before any tap | `ShowCharacters`, then `ReadyButton.onClick` invoked | `ReadyButton` non-interactable, sprite `TA_2D_Btn_Bronze_Pressed`, label colour RGB (0.22, 0.13, 0.02); 0 character-enter requests sent. *(v1.2)* |
| ~~AC-16~~ | ~~FR-07~~ | — | — | Retired by verify v1 (Case 1): D-14 deleted Back |
| AC-17 | FR-07, NFR-06 | The roster with 2 characters | `ScreenTouchTargetTests.CharacterSelectScreen_EveryControlMeetsTheTouchMinimum` runs | It passes: every active `Selectable` not on `OwnerTouchExceptions.CharacterSelect` is ≥ 126 × 126 units and ≥ 8 dp from its neighbours, and every name on that list is still on the screen (D-19). *(v1.2)* |
| AC-18 | FR-08 | 0 characters | `ShowCharacters` | `EmptyRosterPopup` is open over the roster; status line = "No characters"; `ReadyButton` non-interactable on the bronze plate. *(v1.2: the popup is kept, D-20)* |
| AC-19 | FR-08 | The empty-roster popup open | Its primary button is clicked | The popup is closed; server selection shows; `previewCamera.enabled` = `false`. *(v1.2: was "the popup is deleted")* |
| AC-20 | FR-09, NFR-01 | The Character Select prefabs and scene | Every `Image.sprite` is listed | None is one of FR-09's still-banned sprites, and none paints a character value. *(Corrected by verify v1, Case 1: the label-only redraws are allowed)* |
| AC-21 | FR-09, FR-02 | The Character Select prefabs | The sprites of the currency bar, the name panel, the character cards and the "Empty Slot" plate are listed | Currency bar `TA_2D_Roster_TopPills`; name panel `TA_2D_Header_Panel`; a card of a known class its `TA_2D_Roster_Card_{class}`, of an unknown class `TA_2D_Roster_Card_Empty`; empty slots `TA_2D_CharacterSlot_Card_Empty`. Each paints field names or "Empty Slot" only, no name, number or other sample value, and AC-20 still holds. *(Minor 2026-11-06: was "the delivered assets"; Q-01 answered by D-24)* |
| AC-22 | NFR-02 | "Hero" shown, preview on | 120 frames run | The stage's per-frame work satisfies `Is.Not.AllocatingGCMemory()` |
| AC-23 | FR-05, NFR-05 | `SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null` (batch mode), or "Hero"'s race has no dais body | "Hero"'s card is tapped | No exception; `previewCamera.enabled` = `false`; `display` inactive; the side panel and Enter Realm as in AC-06 and AC-14. *(v1.2)* |
| AC-24 | FR-01 | 7 characters; character 2 selected on page 1 | Next, then Prev | After Next: page label "2 / 2"; 2 cards (characters 6–7); Prev interactable, Next non-interactable; no card shows the selected cue; Enter Realm still gold and the dais unchanged. After Prev: page label "1 / 2"; card 2 shows the selected cue. *(new in v1.2)* |
| AC-25 | FR-02 | A character with family 2, job 3, online 93 784 s and a map id `MapNameTable` holds; a second with map id 9999, which it lacks | `ShowCharacters` | The first card's class = "Hunter", online time = "1d 2h", location = the table's name for that id; the second card's location = "Map 9999". *(new in v1.2)* |
| AC-26 | FR-05 | Characters of every family × sex × job group with a body; a bow; a crossbow; a dual weapon | Each card is tapped in turn | Exactly the body for that family, sex and class group is active (`BodyTypeFor`: jobs 0–1 Fighter, 2–3 Ranger, 4–5 Mage); a one-handed weapon is in the right hand only; a bow and a crossbow each in the left hand only, at scale (1, 1, 1), reported as `ShownWeapon` with `ShownOffHandWeapon` null; a dual weapon in both hands, the left copy at scale (1, −1, 1); weapon type 0 shows none. *(new in v1.2; crossbow added by the D-23 Minor)* |
| AC-27 | FR-05 | A dais body with an `Animator` | Its character's card is tapped | The `Animator` enters that race's `_019_select` state, then its stance state when the clip ends. *(new in v1.2)* |
| AC-28 | FR-10 | "Hero" selected | `ChangeName`, `Title`, `NameColor` clicked in turn | `TextEntryPopup` opens titled "CHANGE NAME", then "TITLE"; `NameColorPopup` opens for "Hero". With no character selected, each click opens nothing. All three are children of `TopHeader`. *(new in v1.2)* |
| AC-29 | FR-03, NFR-01 | Profiles with TP and DP `null`; and with TP 432, DP 7 | `CharacterSidePanelView.Bind` | The TP / DP texts read "0" / "0"; then "432" / "7". *(new in v1.2)* |
| AC-30 | FR-01, FR-06, FR-10 | 7 characters, character 1 selected, Enter Realm tapped and its request not yet answered | Card 2, Next and `ChangeName` are clicked | The selection stays character 1; the page stays 1; no popup opens; `ReadyButton` non-interactable on the bronze plate with the dark-brown label; when the answer arrives, Enter Realm returns to gold with the highlighted label. *(new in v1.2; Minor 2026-11-06: the Given was "a T00005 FR-11 edit sent", but that lock is the entering lock; an edit is guarded by its popup, EC-06 and D-25)* |
| AC-31 | FR-01 | 3 characters, character 1 selected | Next | Page label "2 / 2"; 0 `CharacterSlotView`; five "Empty Slot" plates; the dais and Enter Realm unchanged. *(new in v1.2)* |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | More characters than slots | First 10 reachable over the two pages; "Showing 10 of {N} characters" | AC-03 |
| EC-02 | Empty data | 0 characters | Roster layout, the empty-roster popup as the way back, Enter Realm disabled and bronze, no request on tap | AC-01, AC-15, AC-18, AC-19 |
| EC-03 | Unexpected behavior | The list changes between visits; repeated re-entry and page turns | Cards rebuilt from the new list on page 1 with nothing selected; no leftovers; at most one dais body active | AC-13 |
| EC-04 | Failure | No GPU, or the race has no dais body | Dais hidden, roster usable, no exception | AC-23 |
| EC-05 | Permission | Create / Delete tapped before T00007 lands | Non-interactable; nothing happens | AC-14 |
| EC-06 | Unexpected behavior | A card, Prev / Next or a header action tapped while entering the world, or while a T00005 FR-11 edit is in flight | **Entering:** the cards, page bar, header actions and Enter Realm stay locked (`_busy`, T00005 code-review v2 #12); the selection and page do not change; Enter Realm shows bronze while locked. **An edit:** its popup stays open over the roster: the popup's full-screen backdrop takes the tap, its CANCEL is locked and it cannot be reopened over the request (T00005 code-review v2 #11), so the selection, page and Enter Realm do not change (D-25) | AC-30; edit: T00005's `CharacterEditTests.AnEditInFlight_CannotBeCancelledOrReplaced` |
| EC-07 | Empty data | A page turned to with no character on it (page 2 with ≤ 5 characters) | Five "Empty Slot" plates, no card; the selection and the dais are kept | AC-31 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `ScreenPrefabTests` (EditMode) | Existing: `TheSidePanel_ShowsOnePlatePerRosterSlot`, `TheCharacterSelectScene_AuthorsTheDais`, `TheDais_BodiesInstanceTheirSlimDaisPrefabs`, `TheRoster_IsGeneratedFromTheCharacterSlotPrefab_AndNothingElse`; + no banned sprite; + `ReadyButton` carries a `PlateButton` with the gold / bronze plates and both label colours | AC-04, AC-14, AC-20 |
| `CharacterSidePanelTests` (EditMode) | Existing: `OneEmptySlotIsAuthored_AndTheColumnShowsFive`, `ShowPage_NumbersThePage_AndTurnsOffTheButtonThatLeadsNowhere`, `ThePageBar_SitsUnderTheSlots_AtTheColumnWidth`, `Bind_ACharacterWithoutPoints_ShowsZero`, `Bind_WithNothing_ShowsZeroPoints_AndNoNameOrTitle`, `TheHeaderActions_AreWired_AndScaleWithTheHeader`, `TheRankBadge_ShowsTheInsigniaForTheKills` | AC-01, AC-06, AC-07, AC-24, AC-28, AC-29 |
| `RosterAndHeaderActionTests` (EditMode) | Existing: `ClassName_FollowsTheFactionOfTheFamily`, `OnlineTime_ShowsItsTwoLargestUnits`, `MapNames_ComeFromTheTable_ElseTheIdIsShown`, `Fill_LeavesWhatTheEntryDoesNotCarryToThePlaceholder` | AC-05, AC-25 |
| `CharacterDaisPreviewTests` (EditMode) | Existing: `Show_PicksTheBodyByRaceGenderAndClass_AndOnlyIt`, `Show_ABow_IsCarriedInTheLeftHand`, `Show_ACrossbow_IsCarriedInTheLeftHand`, `Show_ADualWeapon_FillsBothHands_AndAnyOtherOnlyTheRight`, `Show_PlaysThatRacesSelectPose`, `AnUnknownRace_HidesTheDais`, `Hide_TurnsEverythingOff`; + **(new)** `Show_WithoutAGraphicsDevice_KeepsTheDaisHidden` | AC-10, AC-11, AC-23, AC-26, AC-27 |
| `PlateButtonTests` (EditMode) **(new)** | `Sync` swaps the plate and, when `label` is assigned, its colour, both ways; with `label` unassigned the label is untouched | AC-14, AC-15 |
| `CharacterSelectionLayoutTests` (EditMode) | Existing: `RosterCards_SitExactlyOnTheEmptySlots`, `ARosterLongerThanTheColumn_ShowsTheFirstCardsOnly`, `ShowingTheRosterTwice_LeavesOnlyTheNewCards`, `BottomRow_IsSymmetricAroundTheReadyPlate`, `RosterCard_WearsItsClassCard` | AC-02, AC-03, AC-13, AC-21 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `ScreenPrefabRuntimeTests` (PlayMode) | Existing: `TheRoster_PagesTenSlots_FiveAtATime`, `TheCharacterSelectPrefab_RunsBothStates_FromAuthoredControls`; + Enter Realm bronze / dark-brown on arrival and gold / highlighted after a tap; + the popup's button returns to server selection | Paging, selection kept across pages, Enter Realm states, the popup | AC-02, AC-03, AC-14, AC-15, AC-18, AC-19, AC-24, AC-31 |
| `CharacterEditTests` (PlayMode) | Existing: `ARequestInFlight_LocksThePageBarCardsAndReady`; + the plate and label colour while locked and after | The lock holds; Enter Realm bronze while locked, gold again after | AC-30 |
| `ScreenTouchTargetTests` (PlayMode) | Existing | Character Select passes with its owner exceptions | AC-17 |
| Dais allocation (PlayMode) | "Hero" on the dais, 120 frames | `Is.Not.AllocatingGCMemory()` | AC-12, AC-22 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Editor Play Mode, dev server with 7 characters of mixed races and classes | Enter the realm; compare with Figma `62:21`; tap a card; turn the page | Same arrangement; nothing selected on arrival; after the tap, that character's body with its weapon plays the select clip then stands, and Enter Realm is gold with its highlighted label; differences limited to D-05's sizes, the page bar, the header actions and the label-only art (D-24) | SC-05, AC-26, AC-27 |
| MT-02 | Dev server with 0 characters | Enter the realm; compare with Figma `66:85`; tap the popup's button | Five empty slots, empty dais, bronze Enter Realm, the empty-roster popup; its button returns to server selection | SC-05, AC-19 |
| MT-03 | A notched phone, landscape | Open the roster | Column, page bar and header actions inside the safe area; the body visible on the dais | AC-17 |

**Test command:** `/Applications/Unity/Hub/Editor/6000.6.7f1/Unity.app/Contents/MacOS/Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode -testResults <file>`, then `-testPlatform PlayMode`.

---

## 13. Security Considerations

### Authentication

- No change; the roster appears only after T00005's authenticated server entry.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Player | Select a character, turn the page, enter the realm; with 0 characters, go back through the popup | N/A |
| Player (before T00007) | — | Create / Delete non-interactable |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| Character list | As received (T00005 §13); count capped at 10 for display | "Showing 10 of {N} characters" |
| Race, sex, job, weapon | An unknown race hides the dais; an unknown job falls back to the race's first body; an unknown weapon shows none (FR-05) | No error shown |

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
  - **Plate state.** `Button.interactable` raises no event: every write to `ReadyButton.interactable` must be followed by `PlateButton.Sync`, or the plate and label colour stay stale (verify v1 Finding #2). `ShowCharacters` must not leave `ReadyButton` interactable with nothing selected.
  - **Label colour.** `PlateButton` colours the TMP label's `color`; the prefab's label uses `m_fontColor` (0.22, 0.13, 0.02) with no vertex gradient. A gradient or colour override on the label would mask the swap.
- **Branch (v1.2).** Two versions of this ticket's roster exist:
  - `origin/T00017` (2026-11-06, 00:08–00:49) has a scrolling ten-slot column.
  - The T00005 working tree has the later owner session's paged roster (D-15), with the T00005 fixes.

  v1.2 specifies the **paged** version. The scrolling commit is superseded. Reconciling the branches is a user step (plan §9) before `/webkit-fix` or `/webkit-implement` edits code; no skill rewrites history.
- **Cross-ticket effects:**
  - **T00005:** its editor-first refactor must be committed first (A-01). Its FR-11 owns what the header actions send (FR-10); its code-review v2 #12 lock covers the page bar and header actions (EC-06). `EmptyRosterPopup` stays (D-20).
  - **T00007:** spec v1.1 moves its Create / Delete entry points onto this ticket's action-row buttons (D-02); its port to the prefabs is T00007's own work.
  - **T00015:** it changes the same prefab and script. Implement T00015 and T00017 one after the other on top of each other, never in parallel branches.
  - **T00018:** faction selection after server selection. It lands after this ticket, nests its panel in `CharacterSelectionUI.prefab`, and wires Change Faction (interactable only with 0 characters).
- **Config / environment:** Layer `CharacterPreview` (user layer 8) in `ProjectSettings/TagManager.asset`. No package or define.
- **Deployment / rollback:** Ships with the client build. Rollback is a `git revert` of the T00017 merge, which restores the three-slot roster.
- **Review findings:**
  - verify v1 #1 — an account with no characters leaves the roster through the empty-roster popup, whose button returns to server selection (D-20) → resolved by spec v1.2, 2026-11-06.
  - verify v1 #2 — `ReadyButton` carries a `PlateButton` (idle bronze, active gold), and every write to `ready.interactable` is followed by `PlateButton.Sync` → fixed 2026-11-06.
  - verify v1 #3 — `CharacterDaisPreview.Show` keeps the dais hidden without a graphics device. Tests that need it shown stand in for a device through the internal `GraphicsAvailable` seam, so `-nographics` runs still cover them → fixed 2026-11-06.
  - verify v1 #4 — the spec records the owner's decisions rather than the code returning to v1.1 → resolved by spec v1.2, 2026-11-06.
  - verify v2 #1 — every Character Select popup (empty-roster, text entry, name colour) comes after `CharacterSelection` among the screen's children, so it draws over the roster and its full-screen backdrop takes the roster's taps → fixed 2026-11-06.
  - verify v2 #2 — every EditMode test that needs the dais shown stands in for a graphics device through `CharacterDaisPreview.GraphicsAvailable` (`DaisControllerTests` included), so the suite stays green under `-nographics` → fixed 2026-11-06.
  - code-review v1 #1 — an Editor menu that opens a scene in Single mode first offers to save the open scenes and stops if the user cancels (`CharacterSelectDaisBuilder`, as `DaisBodyWiring`) → fixed 2026-11-06.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | T00005's editor-first refactor and the T00016 fix are committed before implementation, and T00017 branches from them | No prefab structure to re-lay out; every Frontend task stops | Unconfirmed — uncommitted on branch `T00005` (2026-11-04) |
| A-02 | An account has 10 character slots per realm (v1.2, was 5; D-15) | `maxSlots` changes; one authored value | Owner layout 2026-11-06; the server's slot count is still T00007 Q-05 |
| ~~A-03~~ | ~~The default dais model is `Human.prefab` for every character~~ | — | Retired by v1.2: superseded by D-17 (the list carries race, sex, class and weapon) |
| ~~A-04~~ | ~~The designer can export the design's art without its text layers (Q-01)~~ | — | Retired 2026-11-06: not needed, Q-01 answered by D-24 |
| A-05 | ~~The name panel's and stats panel's actions have no function in this ticket~~ | — | Retired by v1.2: the name panel's actions act (D-18); the stats panel left with FR-04 |
| A-06 | The selected slot keeps today's cue (outline + "SELECTED" badge); the design shows a single character and no cue | The cue is restyled in the prefab | Unconfirmed |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Keep a Back button and a status line, restyled, although the design has neither. **The Back half is superseded by D-14 and D-20** (no Back; the empty account's popup is the way back); the status line stands | Follow the design exactly; Back only | Owner decision, 2026-11-04. Without Back, changing realm means restarting the app; the status line carries "Entering world..." and T00007's messages |
| D-02 | The design's round Create and Delete buttons are the entry points for T00007's creation and deletion, replacing T00007's empty card, "+ Create" card and long-press | Keep T00007's entry points | Owner decision, 2026-11-04; T00007 spec v1.1 records it |
| D-03 | Art painting sample values is used only as text-free exports from the designer; text-free stand-ins until they arrive. **The exports are superseded by D-24** (the label-only art in place stands); the ban on art that paints values stands | Use the art as-is; edit the PNGs in-house | Owner decision, 2026-11-04. Painted values would show every player "TP 432", "Name JL", "Level 70" (T00005 verify v1 #7, NFR-01) |
| D-04 | The dais shows a 3D model through a preview camera rendering into a `RenderTexture` displayed by a `RawImage` in the canvas | Splitting `ScreenCanvas` into a camera-space backdrop and an overlay; camera stacking over an overlay canvas; the Figma "Fighter" render as a static image | Owner chose the 3D model (2026-11-04). The overlay canvas draws over any 3D, so the model must be in the canvas. A `RawImage` keeps the shared `ScreenCanvas` intact and lets a designer place the figure in the prefab. T00007 D-06 rejected a `RenderTexture` for a full-screen stage, which this is not |
| D-05 | The 48 dp / 8 dp rules win over the design's sizes. Slots are 126 units tall; the column starts 60 below the top margin; the action row spreads by the 8 dp gap; Back sits in the **top-right** corner. **Superseded by D-19** for the controls on `OwnerTouchExceptions.CharacterSelect`, and by D-14 for Back | Design sizes (slots 40.6 dp, circles 31.9 dp) | `mobile-game.md` §2.B and T00005 design-review v1 #1. At 48 dp the five-slot column needs the left side's full height, so Back moves to the free top-right corner; the owner's answer placed it top-left, and this is the nearest position that fits |
| D-06 | The five "Empty Slot" cards are authored; character slots are spawned over them in an identically laid-out column | Spawning empty cards per missing slot; one mixed column | Only server-driven content is generated (T00005 D-16); placeholders are static art a designer edits |
| D-07 | Name-panel and stats-panel actions with no function are drawn as art, not as disabled buttons | Disabled `Button`s at 48 dp | They look identical, and 48 dp buttons do not fit inside the design's panels. The ticket that implements an action restores its `Button` |
| D-08 | A dedicated `CharacterPreview` layer isolates the rig | Placing the rig out of the main camera's view on `Default` | Explicit culling; the main camera never renders the model |
| D-09 | Rank stars are hidden while no rank is known | Showing the design's three stars | No data backs them (NFR-01) |
| D-10 | The dais component is named `CharacterDaisPreview`, distinct from T00007's `CharacterPreviewStage` | Reusing T00007's class; giving this one the same name | T00007's `CharacterPreviewStage` (on `origin/T00007`, `Assets/Scripts/UI/Screens/CharacterPreviewStage.cs`) instantiates a race prefab per choice on the creation stage, which is a different job, and it is unmerged. The same name would make the two branches collide in one file. When the character list carries race (A-03), the dais can host T00007's stage to swap its model |
| D-11 | The roster column is the owner-built `CharacterSidePanel.prefab`: `TopPills` (TP / DP), `TopHeader` (name, title, rank badge) and the empty slots. It is 437 wide, every row shares one left edge, and the gaps are 23 units (8 dp is 21; 23 clears the touch-gap test's floor). Heights are each art's shape at that width: pills 33, header 158, slots 126 (48 dp) | Rows at 327 wide; the slots letterboxed at 126 | Owner decision, 2026-11-04 ("126-tall slots, aligned"). The art is drawn with preserve-aspect, so a 649 × 187 card is exactly 126 tall at 437 wide. The labels are anchored as fractions of their art, beside the painted "TP:" / "Name:" field names, so they hold values only |
| D-12 | One empty-slot card is authored; `CharacterSidePanelView` clones it at runtime until there are `slotCount` (5). **Supersedes D-06's five authored cards** | Five authored cards | Owner decision, 2026-11-04 ("array nalang, 1 image"). Cloning an authored template is the server-row pattern (T00005 D-16) |
| D-13 | The name header's rank badge shows the character's **kill rank**: 30 ranks with thresholds from `data.sah` `Character/KillStatus.SData` (150, 300 … 3000 by 150, then 3750, 4500, 5400, 6300, 7200, 8400, 10200, 11400, 12000, 12288; the same for both factions). Insignia from `Interface/grade2.png` (Blue I–★★★ for ranks 1–15, Yellow for 16–30), held in `Assets/UI/Rank/KillRankTable.asset`. The badge is hidden while `CharacterProfile.PvpKills` is unknown (which is today: the character list carries no kills) or below rank 1. It is art, not a button. **Supersedes D-09** | A fixed badge; Blue I as a default | Owner decision, 2026-11-04 ("Kill rank, hidden until data") |
| D-14 | The character cards sit on the side column's empty slots: `Slots` holds `EmptySlots` and `CharacterSlots` in one area with identical layouts, so card *i* covers slot *i*. `CharacterSlot.prefab` is 437 × 126 on the neutral `TA_2D_Roster_Card_Empty` (class cards when the class is known), with values only beside the painted field names. `maxSlots` is 5. `CharacterPreview`, `CharacterInformation`, `RosterSlots` and **Back** leave the screen prefab, as the owner deleted them (Back is not in the design; `CharacterSelectionView.backButton` is optional). The rank badge has no authored sprite, and Name / Title are blank until bound (owner's clears, 2026-11-04) | Restoring the old parts; leaving the scene-level removals | Owner decision, 2026-11-04 ("Cards on the new empty slots"). The scene places the screen prefab whole again. The stats panel (FR-04) is not in the current layout; `CharacterSelectionView.information` is optional |
| D-15 | The roster holds **10 slots, 5 per page**, with a page bar (Prev, `"{page} / {pages}"`, Next) under the fifth plate. **Supersedes the five-slot column** of FR-01 v1.1 and `origin/T00017`'s scrolling ten-slot column | Five slots; ten in one scrolling column | Owner decision, 2026-11-06 ("Pages of 5", confirmed in `/webkit-specify` v1.2) |
| D-16 | **Nothing is selected on arrival**; a card tap selects. Supersedes FR-01 v1.1's "the first character is selected" | Auto-select the first character | Owner decision, 2026-11-05 |
| D-17 | The dais shows **each character's own body**: race, sex and class group, holding its weapon (bow and crossbow left, dual both; D-23), playing the select clip once then its stance, from 16 slim `_Dais.prefab` bodies. **Supersedes A-03** | One default model for all | Owner decision, 2026-11-05; the list now carries the fields (T00005 D-09) |
| D-18 | Change Name, Title and Name Color sit in the name panel's header and **act** (T00005 FR-11). **Supersedes D-07 for these three** | Drawn as art with no function | Owner decision, 2026-11-05 |
| D-19 | The controls on `OwnerTouchExceptions.CharacterSelect` keep their **design size**, under the 48 dp floor. **Supersedes D-05 for those controls only** | 48 dp everywhere | Owner decision, 2026-11-05; the test still checks every name is on the screen |
| D-20 | `EmptyRosterPopup` **stays** as the empty account's way back to server selection. **Supersedes FR-08 v1.1's "no popup"** | A Back button; no way back | Owner decision, 2026-11-06 ("Keep the popup") |
| D-21 | Unknown **TP / DP read "0"**, as the design draws them. An exception to NFR-01's placeholder rule for these two values only | `CharacterProfile.Placeholder` ("—") | Owner decision, 2026-11-06 ("Show 0, as Figma") |
| D-22 | The main plate reads **"ENTER REALM"** (the owner's authored text). It turns **gold only once a character is selected**, and then its **label takes the gold's highlight colour**, `CardPalette.LoginAccentBright` (RGB 1, 0.90, 0.60), the palette's highlight for the gold family: 5.16:1 against the plate's average, 3.03:1 on its brightest 5 % (white was first chosen, then changed the same day at the owner's request). While nothing is selected it is bronze, disabled, with the authored dark-brown label (RGB 0.22, 0.13, 0.02). `PlateButton` gains optional label colours for this | "READY"; one label colour for both plates | Owner decisions, 2026-11-06 ("Enter Realm, gold/bronze"; "gold only once a character is selected, and the label white"; then "a highlight colour that suits the gold, like white") |
| D-23 | A **bow and a crossbow** are carried in the **left** hand, unmirrored, and stay the character's weapon (`ShownWeapon`); only a dual weapon's second copy is mirrored. `WeaponMount.Show(mesh, material, mirrored)` takes the mirror from the weapon, not the hand | Crossbow in the right hand (the T00005 working tree, 2026-11-06 09:45, recorded there as "unverified against the real game"); the bow on the mirrored off-hand mount | Owner asked to check Shaiya Core's own handling (2026-11-06). Measured on the game's ranger bodies (`elwr`, `elmr`) posed in their own clips: in `_055_crboready` / `_056_crboattack` the right hand stays 2–6 % of body height from a left-held crossbow, against 9–15 % for the left hand on a right-held one, and renders show it level and aimed only when left-held; in `_031_bowattack` the left arm is the extended one (reach 0.42–0.63 vs 0.08–0.19). Mirroring a crossbow would point its stock backwards. Matches `origin/T00017` commit `4075050` |
| D-24 | **Q-01 is answered by the art already in the prefabs**: `TA_2D_Roster_TopPills` (currency bar), `TA_2D_Header_Panel` (name panel), the six `TA_2D_Roster_Card_{class}` cards, `TA_2D_Roster_Card_Empty` (unknown class) and `TA_2D_CharacterSlot_Card_Empty` ("Empty Slot"). Each paints field names or static text only, so it meets FR-09 as the design's art; no designer export is needed. **Supersedes D-03's "text-free exports from the designer"**; its ban on art that paints values stands | Wait for the designer's text-free exports (plan TASK-09) | Owner decision, 2026-11-06 ("close Q-01"). Checked the same day: TopPills paints only "TP:" / "DP:" and two icons; `Roster_Card_Empty` only its four field names; `CharacterSlot_Card_Empty` the static "Empty Slot"; verify v1 had found `Header_Panel` and the six class cards label-only (redrawn in `197d7ee`). The owner accepted the UI as built (MT-01 / MT-02 waived). A later export is a sprite swap (NFR-04) |
| D-25 | **An FR-11 edit in flight is guarded by its popup, not by the roster lock.** `_busy` locks the roster only while a server's character list is loading or the world is being entered (T00005 code-review v2 #12). During a rename, title or name-colour request the popup stays open: its root is a full-screen backdrop that takes every tap (`Popup.prefab`, raycast target on), its CANCEL is locked and it cannot be reopened over the request (T00005 code-review v2 #11) | Taking the `_busy` lock during edits too | Owner approved, 2026-11-06. The code already behaves so, and the backdrop makes a second lock add nothing. AC-30 and EC-06 had said an edit takes the lock: a spec error, not a requirement change |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| ~~Q-01~~ | ~~Please export, without their text layers, from Figma `7x7zBTJiNFpHGxcWyUWStE`: the currency bar (`48:4`), the name panel (`48:2`), the six class cards (`68:2` – `68:7`) and one neutral roster card~~. **Answered 2026-11-06 by D-24:** no export is needed; the label-only art in place stands | Ticket owner | Nothing (TASK-09 retired) |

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
| 1.1 | 2026-11-06 | Minor | FR-01 placeholders per D-12; FR-03 name, title and badge per D-11 / D-13 / D-14 (TP/DP untouched); FR-04 with AC-08 / AC-09 retired per D-14; FR-07's Back and AC-16 retired per D-14; FR-09's ban list, and AC-20, allow the label-only redraws of `TA_2D_Header_Panel` and six class cards; AC-06 / AC-07 wording | Spec error found by verify run v1 (Case 1): the FRs and ACs contradicted the spec's own D-11 – D-14, and FR-09 banned files whose content no longer breaks its rule. No requirement moves. The owner decisions of 2026-11-05/06 are not applied here (verify v1 Finding #4, Case 2) | §6, §10, §16 |
| 1.2 | 2026-11-06 | Major | Owner decisions of 2026-11-05/06 adopted: D-15 ten slots in pages of five; D-16 nothing selected on arrival; D-17 each character's own body, weapon and select clip (A-03 retired); D-18 header actions act; D-19 design-size touch exceptions; D-20 the empty-roster popup kept as the way back; D-21 unknown TP / DP read "0"; D-22 "Enter Realm", gold with a white label only once a character is selected, bronze otherwise. New FR-10; FR-01, FR-02, FR-03, FR-05, FR-06, FR-07, FR-08 rewritten; AC-24 – AC-31 and EC-07 added; A-05 retired; D-01 and D-05 partly superseded | **Reason:** verify v1 Finding #4 (Case 2); the owner's answers in this run, and the Enter Realm rule given during it. **Impact:** closes Findings #1 (FR-08 now keeps the popup) and #4 spec-side. Code still owed: Finding #2 (label "Enter Realm", `PlateButton` with label colours, `Sync` after every `interactable` write, no interactable Enter Realm with nothing selected) and Finding #3 (the GPU guard). `origin/T00017`'s scrolling column is superseded by the paged working tree (§14 Branch) | Metadata, §1, §2, §3, §4, §5, §6, §7, §8, §10, §11, §12, §13, §14, §15, §16 |
| 1.2 | 2026-11-06 | Minor | D-23: a crossbow, like a bow, is carried in the left hand, unmirrored; FR-05's Weapon bullet, AC-26 and §12's test names say so | Owner asked to check Shaiya Core's handling while merging `T00005` into `T00017`: the two branches disagreed on the crossbow, and the game's ranger clips settle it (D-23). No other requirement moves | §6 FR-05, §10 AC-26, §12, §15 |
| 1.2 | 2026-11-06 | Minor | Review findings recorded — /webkit-fix T00017 --verify (run v1): #1 – #4 | Fix pass v1.1: #2 and #3 fixed, #1 and #4 resolved by v1.2 | §14 |
| 1.2 | 2026-11-06 | Minor | D-22: Enter Realm's label on the gold plate takes `CardPalette.LoginAccentBright` (RGB 1, 0.90, 0.60), the gold family's highlight, instead of white | Owner request (UI adjustment): "a highlight colour that suits the gold, like white". Measured on the plate: 5.16:1 average, 3.03:1 on its brightest 5 % (white 6.37 / 3.74; `LoginGold` 4.50 / 2.64, too weak there) | §1, §4, §5, §6 FR-06, §7 NFR-06, §10 AC-14 / AC-30, §12, §15 D-22 |
| 1.2 | 2026-11-06 | Minor | MT-01 / MT-02 (side-by-side with Figma `62:21` / `66:85`) waived: the owner accepted the Character Select UI as built | Owner decision: "the UI is all good now, no need to compare with Figma; only the Enter Realm text colour to fix". SC-05 is met by the owner's acceptance instead of the comparison; AC-21 still waits on Q-01 | §12 MT-01, MT-02 (by this note) |
| 1.2 | 2026-11-06 | Minor | Q-01 answered (D-24): the label-only art in place is the design's art, and no designer export is needed. FR-09's art list names the sprites actually used (its stand-in list, `TA_2D_Roster_HeaderCard_Blank` and "a blank strip", is not in use); AC-21 checks the art in place; A-04 retired; the Figma export row is N/A. Status Draft → **Approved**: no open question is left, and the owner approved v1.2 | Owner decision: "close Q1", with the record and a verify run to close the ticket. **Impact:** plan TASK-09 retired; no code change | Metadata, §1, §2 SC-02, §4, §6 FR-09, §7 NFR-04, §8 External Services, §10 AC-21, §12, §15 A-04, D-24, Q-01 |
| 1.2 | 2026-11-06 | Minor | AC-30 and EC-06 restated (D-25): the roster lock is the entering lock; an FR-11 edit in flight is guarded by its popup's full-screen backdrop and locked CANCEL. §5 Flow 1's failure path follows | Spec error: AC-30 / EC-06 said an edit takes the `_busy` lock, which neither T00005 nor this ticket ever built (implement run 2026-11-06, `task.md` §4). Owner approved the restatement. No code change | §5, §10 AC-30, §11 EC-06, §15 D-25 |
| 1.2 | 2026-11-06 | Minor | Three stale phrases corrected: §8's `CharacterActions.prefab` row quoted `activeLabelColor` RGB (1, 1, 1) (D-22's Minor made it `LoginAccentBright`); FR-06, §8, AC-14 and D-22 quoted the label as "Enter Realm", while the owner authored "ENTER REALM" (`CharacterSelectionUI.prefab:757`, 2026-11-05); §8 Layout still placed "rank stars" (D-13 replaced them with the kill-rank badge) | Spec error found by verify run v2 (Case 1). No requirement moves | §6 FR-06, §8, §10 AC-14, §15 D-22 |
| 1.2 | 2026-11-06 | Minor | Review findings recorded — /webkit-fix T00017 --verify (run v2): #1 – #2. Status → Done: verify ✅ PASS (after fix pass v2.1), every plan task ticked or retired, no open question | Fix pass v2.1 | §14, Metadata |
| 1.2 | 2026-11-06 | Minor | Review findings recorded — /webkit-fix T00017 --code-review (run v1): #1 (#2 – #5, named by the owner, fixed too: the dais rebuild validates before it touches the scene and is tested; two doc corrections) | Fix pass v1.1 | §14 |
