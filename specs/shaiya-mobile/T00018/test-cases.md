# Webkit Manual Test Cases

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00018 (shaiya-mobile) |
| Branch | `T00018` |
| Specification File | [spec.md](./spec.md) — version 1.2, status Done |
| Build Under Test | Working tree at commit `2afa2d3`; `bundleVersion` 0.9.0, `AndroidBundleVersionCode` 9 |
| Test Run | v1 — initial |
| Run Date | Not run yet |
| Tester | Not run yet |

---

## 1. Run Summary

### Status

⏳ NOT RUN

| Total | ✅ Pass | ❌ Fail | ⚠ Partial | 🚫 Blocked | ⏳ Not run |
| --- | --- | --- | --- | --- | --- |
| 16 | 0 | 0 | 0 | 0 | 16 |

**Summary:** 16 cases ready to run; nothing executed yet. They are ordered so Setup B (the dev server against the real database) runs first as TC-01 – TC-13, then Setup A or a device for the three layout cases. Everything that automated tests already cover is listed in §5 rather than repeated here, so this script is only the work a person has to do.

---

## 2. Environment & Setup

- **Where to run it:** two setups, named in each case.
  - **Setup A — Editor:** open the project in Unity 6000.6.7f1, open `Assets/Scenes/Login.unity`, press Play. The Editor starts its own demo server automatically **only when nothing is listening on port 30800**, so close `ShaiyaDevServer.exe` first if you want Setup A.
  - **Setup B — dev server against the real database:** run `shaiya-mobile/tools/DevServer/dist/ShaiyaDevServer.exe`, press **Start**, then play `Login.unity` (or run a client build). This is the setup for every case that checks what the server stores.
  - **Setup C — device:** an Android build installed on a phone **with a notch or punch-hole camera**. Used by TC-14 only.
- **Services that must be running:**
  - Setup A: none — the Editor demo server starts itself.
  - Setup B: SQL Server with `PS_GameData` and `PS_UserData` ONLINE, `sqlcmd` on PATH, and `ShaiyaDevServer.exe` started.
  - **If you changed `dev_server.py`, rebuild first:** `python tools/DevServer/build_exe.py`. The `.exe` freezes the Python inside itself, so a source change is invisible until you do (spec §14).
- **Accounts:** credentials are **not** written here. Setup A's demo accounts and their passwords are defined in `NetworkSessionManager.EmbeddedDemoServer._accounts`; Setup B reads `PS_UserData.dbo.Users_Master`.

  | Account | UserUID | `UserMaxGrow` row | Characters on server 1 | Use it for |
  | --- | --- | --- | --- | --- |
  | `normal3` | 8 | none | 0 | The new-account path (TC-01 – TC-03, TC-05 – TC-08) |
  | `normal4`, `normal5`, `admin2` – `admin5` | 9, 10, 2 – 5 | none | 0 | Spare new accounts if you need to re-run without resetting |
  | `normal1`, `normal2` | 6, 7 | `Country = 1` | 0 | Already chose; Change Faction is live (TC-09) |
  | `admin1` | 1 | none | **6** | An account with characters (TC-04, TC-10) |

- **Data that must exist first:** nothing to create. The table above is the live state as of 2026-11-08; confirm it with:

  ```sql
  SELECT u.UserUID, u.UserID, ISNULL(CONVERT(varchar, m.Country), '(no row)') AS Country,
         (SELECT COUNT(*) FROM PS_GameData.dbo.Chars c
           WHERE c.UserUID = u.UserUID AND c.Del = 0 AND c.ServerID = 1) AS chars
    FROM PS_UserData.dbo.Users_Master u
    LEFT JOIN PS_GameData.dbo.UserMaxGrow m ON m.UserUID = u.UserUID AND m.ServerID = 1
   ORDER BY u.UserUID;
  ```

- **Reset between runs:** TC-02 writes a row. To run the new-account cases again with the same account:

  ```sql
  DELETE FROM PS_GameData.dbo.UserMaxGrow WHERE ServerID = 1 AND UserUID = 8;  -- normal3
  ```

  Or simply use the next unused account from the table. Nothing else persists.
- **Known noise — not this ticket's:**
  - The roster shows **no faction text anywhere**. `CharacterProfile.Faction` is rendered only by `CharacterInformationView`, which is in no prefab and no scene, so do not hunt for "Faction: Alliance of Light" on screen. See §5.
  - **Create**, **Delete** and **Settings** on the roster are deliberately disabled (they wait on T00007).
  - The populated roster has no Back button — only the empty roster does. That is T00017's layout, noted OUT OF SCOPE by this ticket's reviews.

---

## 3. Test Cases

| ID | Title | Priority | Type | Covers | Status |
| --- | --- | --- | --- | --- | --- |
| TC-01 | A new account reaches the faction panel, not the roster | P1 | Happy path | AC-27, FR-01, FR-02, Flow 1 | ⏳ Not run |
| TC-02 | Confirming a faction shows the roster and the server stores the choice | P1 | Happy path | AC-28, FR-04, FR-09, Flow 1 | ⏳ Not run |
| TC-03 | Re-entering the realm skips the faction step | P1 | State | AC-05, AC-28, Flow 2 | ⏳ Not run |
| TC-04 | An account that already has characters never sees the panel | P1 | Alternate | FR-02, D-23, Flow 2 | ⏳ Not run |
| TC-05 | The empty roster can be left | P1 | Regression | verify v1 #1 | ⏳ Not run |
| TC-06 | Both halves stay shaded until one is chosen | P2 | Happy path | AC-03, FR-03, D-13 | ⏳ Not run |
| TC-07 | Back from the panel returns to the server list | P2 | Alternate | AC-15, EC-09 | ⏳ Not run |
| TC-08 | Change Faction asks first, and No changes nothing | P2 | Alternate | AC-25, D-14 | ⏳ Not run |
| TC-09 | Change Faction reopens the step on the current faction | P2 | Alternate | AC-06, FR-05, Flow 3 | ⏳ Not run |
| TC-10 | Change Faction is unavailable once the account has a character | P2 | Permission | AC-07, EC-03, D-01 | ⏳ Not run |
| TC-11 | A dropped connection during the lookup returns to the server list | P2 | Negative | AC-13, EC-04 | ⏳ Not run |
| TC-12 | A database failure sends the player to the roster, not the panel | P2 | Regression | verify v1 #2, EC-13 | ⏳ Not run |
| TC-13 | A locked Back dims its label with its plate | P2 | Regression | design-review v1 #1 | ⏳ Not run |
| TC-14 | The panel is usable on a notched phone | P3 | Edge | AC-18, NFR-06, MT-03 | ⏳ Not run |
| TC-15 | The panel fills the screen with no black bars | P3 | Edge | AC-30, NFR-07 | ⏳ Not run |
| TC-16 | A disabled Confirm is still readable | P3 | Edge | AC-31, NFR-07 | ⏳ Not run |

---

### TC-01 — A new account reaches the faction panel, not the roster

- **Priority:** P1 — this is the feature's reason to exist.
- **Type:** Happy path
- **Covers:** AC-27, FR-01, FR-02, spec Flow 1 steps 1 – 2
- **Depends on:** None — can be run on its own
- **Preconditions:** Setup B. `ShaiyaDevServer.exe` started. At the login screen, not logged in.
- **Test data:** account `normal3` (UserUID 8 — no `UserMaxGrow` row, 0 characters)
- **Steps:**
  1. Log in as `normal3`.
  2. On the server list, tap **Enter** on the first realm.
- **Expected Result:** The faction panel is shown — the painted artwork with Union of Fury on the **left** and Alliance of Light on the **right**. The character roster is **not** shown at any point.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** —
- **Notes:** The dev-server window logs `faction for normal3: none` when the lookup is answered correctly.

### TC-02 — Confirming a faction shows the roster and the server stores the choice

- **Priority:** P1 — the one write this feature makes; a wrong value here is wrong data.
- **Type:** Happy path
- **Covers:** AC-28, FR-04, FR-09, spec Flow 1 steps 3 – 5
- **Depends on:** TC-01 must pass first (continue from its panel)
- **Preconditions:** The faction panel open for `normal3`, nothing chosen yet.
- **Test data:** choose **Union of Fury** (the left half)
- **Steps:**
  1. Tap the **Union of Fury** half.
  2. Tap **Confirm**.
  3. After the roster appears, run:
     `SELECT Country, MaxGrow FROM PS_GameData.dbo.UserMaxGrow WHERE ServerID = 1 AND UserUID = 8;`
- **Expected Result:** The roster is shown (empty, with "Empty Slot" plates), and the query returns **exactly one row** with `MaxGrow = 3`.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** Keep the `Country` value the query returned — it is what settles spec assumption **A-02**.
- **Notes:** **Record the `Country` value even though the case passes either way.** The spec assumes `0 = Light, 1 = Fury`, while the server's own `Obelisk.ini:3` says `0=Neutral, 1=Light, 2=Fury`. If you chose Union of Fury and the stored value is **not** `1`, say so — it is a one-line change in `PacketSerializer.cs:13`, and this is the only observation that can settle it.

### TC-03 — Re-entering the realm skips the faction step

- **Priority:** P1 — if the choice does not survive, the player meets the panel forever.
- **Type:** State / persistence
- **Covers:** AC-05, AC-28 (second half), spec Flow 2
- **Depends on:** TC-02 must pass first
- **Preconditions:** `normal3` has completed TC-02 and is on the roster.
- **Test data:** None
- **Steps:**
  1. Quit the client (stop Play Mode, or close the build).
  2. Start it again and log in as `normal3`.
  3. Tap **Enter** on the first realm.
- **Expected Result:** The roster is shown directly. The faction panel does **not** appear.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** —
- **Notes:** Leave `ShaiyaDevServer.exe` running between steps; only the client restarts.

### TC-04 — An account that already has characters never sees the panel

- **Priority:** P1 — an existing player must not be interrupted on every entry.
- **Type:** Alternate path
- **Covers:** FR-02, spec D-23, Flow 2
- **Depends on:** None
- **Preconditions:** Setup B, at the login screen.
- **Test data:** account `admin1` (UserUID 1 — **no** `UserMaxGrow` row, but **6** characters)
- **Steps:**
  1. Log in as `admin1`.
  2. Tap **Enter** on the first realm.
- **Expected Result:** The roster is shown with `admin1`'s characters. The faction panel does **not** appear.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** —
- **Notes:** This account is the reason D-23 exists: it has characters but no stored row, so the server answers from the characters instead of asking again. The dev-server window logs `faction for admin1: 0`.

### TC-05 — The empty roster can be left

- **Priority:** P1 — regression. This state once had no exit at all; the only way out was killing the app.
- **Type:** Regression
- **Covers:** verify v1 Finding #1
- **Depends on:** TC-02 must pass first (it produces the empty roster)
- **Preconditions:** `normal3` on its empty roster, having just chosen a faction.
- **Test data:** None
- **Steps:**
  1. Find the **Back** button at the top-right of the roster.
  2. Tap it.
- **Expected Result:** The server list is shown again.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** —
- **Notes:** On this screen **Enter Realm**, **Create**, **Delete** and **Settings** are all unavailable, so Back is the only way out. If it is missing or does nothing, stop and report it — that is the exact defect this case exists for.

### TC-06 — Both halves stay shaded until one is chosen

- **Priority:** P2 — the panel must read as "nothing picked yet".
- **Type:** Happy path
- **Covers:** AC-03, FR-03, D-13
- **Depends on:** None (use a fresh account, e.g. `normal4`)
- **Preconditions:** Setup B. The faction panel just opened for an account with no faction, nothing tapped yet.
- **Test data:** account `normal4` (UserUID 9)
- **Steps:**
  1. Look at both halves of the artwork and at the **Confirm** button.
  2. Tap the **Union of Fury** half.
  3. Look at both halves and at **Confirm** again.
- **Expected Result:** Before the tap, **both** halves are shaded and Confirm sits on its dark bronze plate and cannot be pressed. After the tap, only the Union of Fury half is bright, Alliance of Light stays shaded, and Confirm is on its gold plate and can be pressed.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** A screenshot before and after the tap.
- **Notes:** Do not tap Confirm — TC-07 continues from here.

### TC-07 — Back from the panel returns to the server list

- **Priority:** P2 — the player must be able to change their mind before committing.
- **Type:** Alternate path
- **Covers:** AC-15, EC-09
- **Depends on:** TC-06 (continue from its panel, with Union of Fury selected)
- **Preconditions:** The faction panel open for `normal4`, Union of Fury selected, Confirm **not** tapped.
- **Test data:** None
- **Steps:**
  1. Tap **Back** at the top-right of the panel.
  2. Run `SELECT COUNT(*) FROM PS_GameData.dbo.UserMaxGrow WHERE ServerID = 1 AND UserUID = 9;`
- **Expected Result:** The server list is shown, and the query returns **0** — nothing was saved.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** —
- **Notes:** `normal4` stays unused by this case, so it is still available as a fresh account afterwards.

### TC-08 — Change Faction asks first, and No changes nothing

- **Priority:** P2 — the original client asks before a destructive-looking action (sysmsg 10098).
- **Type:** Alternate path
- **Covers:** AC-25, D-14
- **Depends on:** None
- **Preconditions:** Setup B. Logged in as `normal1` and on its roster (it has a faction and 0 characters).
- **Test data:** account `normal1` (UserUID 6)
- **Steps:**
  1. Tap **Change Faction**.
  2. Read the question.
  3. Answer **No**.
- **Expected Result:** The question reads "Do you want to go back to where you can select the country?", and after No the roster is unchanged — the faction panel never opens.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** A screenshot of the question.

### TC-09 — Change Faction reopens the step on the current faction

- **Priority:** P2 — an empty account may still change its mind.
- **Type:** Alternate path
- **Covers:** AC-06, FR-05, spec Flow 3
- **Depends on:** TC-08 (same account, same roster)
- **Preconditions:** `normal1` on its roster, the TC-08 question dismissed.
- **Test data:** account `normal1` (UserUID 6)
- **Steps:**
  1. Tap **Change Faction** and answer **Yes**.
  2. Look at which half is bright and at the **Confirm** button.
- **Expected Result:** The faction panel opens with the account's **current** faction already chosen (that half bright, the other shaded) and **Confirm cannot be pressed**, because nothing has changed yet.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** —
- **Notes:** Tapping the other half then makes Confirm pressable; confirming it writes the new faction and returns to the roster. Reset with `UPDATE PS_GameData.dbo.UserMaxGrow SET Country = 1 WHERE ServerID = 1 AND UserUID = 6;` if you want `normal1` back as it was.

### TC-10 — Change Faction is unavailable once the account has a character

- **Priority:** P2 — the faction is fixed once characters exist.
- **Type:** Permission
- **Covers:** AC-07, EC-03, D-01
- **Depends on:** None
- **Preconditions:** Setup B. Logged in as `admin1` and on its roster.
- **Test data:** account `admin1` (UserUID 1 — 6 characters)
- **Steps:**
  1. Look at the **Change Faction** button.
  2. Tap it.
- **Expected Result:** The button is visibly greyed out, and tapping it does nothing — no question appears and the faction panel does not open.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** —

### TC-11 — A dropped connection during the lookup returns to the server list

- **Priority:** P2 — a real outage must not strand the player on a dead screen.
- **Type:** Negative
- **Covers:** AC-13, EC-04
- **Depends on:** None
- **Preconditions:** Setup B. Logged in as `normal5` (UserUID 10), on the server list, `ShaiyaDevServer.exe` running with its window visible.
- **Test data:** account `normal5`
- **Steps:**
  1. Tap **Enter** on the first realm.
  2. **Immediately** press **Stop** in the dev-server window, before the next screen appears.
- **Expected Result:** The server list is shown again with the status line reading "Cannot reach server".
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** —
- **Notes:** Timing is tight against localhost. If the roster or the panel appears first, press Start again, go back to the server list and retry. Press Start before moving on.

### TC-12 — A database failure sends the player to the roster, not the panel

- **Priority:** P2 — regression. Answering "no faction" on a database error opened a panel whose Confirm the same broken database would refuse.
- **Type:** Regression
- **Covers:** verify v1 Finding #2, EC-13
- **Depends on:** None
- **Preconditions:** Setup B, at the login screen, `ShaiyaDevServer.exe` **stopped**.
- **Test data:** account `admin1`; database server value `localhost\NOPE`
- **Steps:**
  1. In the dev-server window, set the database server field to `localhost\NOPE` (an instance that does not exist) and press **Start**.
  2. Log in as `admin1` and tap **Enter** on the first realm.
- **Expected Result:** The client reaches the **roster** (empty, because the character list also fails). The faction panel does **not** appear.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** The dev-server window should log `faction lookup failed, leaving it unanswered`.
- **Notes:** Put the database server field back to its normal value and press Start again before running anything else.

### TC-13 — A locked Back dims its label with its plate

- **Priority:** P2 — regression. The plate dimmed while the label stayed bright, so a locked control looked broken rather than disabled.
- **Type:** Regression
- **Covers:** design-review v1 Finding #1
- **Depends on:** None
- **Preconditions:** Setup B. The faction panel open for an account with no faction, with a half already chosen. `ShaiyaDevServer.exe` running with its window visible.
- **Test data:** account `normal5` (UserUID 10)
- **Steps:**
  1. Tap a faction half so Confirm turns gold.
  2. Tap **Confirm**, and **immediately** press **Stop** in the dev-server window.
  3. While the status line reads "Joining faction...", look at the **Back** button in the top-right.
- **Expected Result:** Back's plate and its "Back" label are dimmed **together** — the label is not bright gold over a washed-out plate.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** A screenshot taken while the status reads "Joining faction...".
- **Notes:** Stopping the server holds the busy state open long enough to look; otherwise it is sub-second. The panel then unlocks with "Cannot reach server". Press Start again afterwards, and check with `SELECT COUNT(*) … UserUID = 10;` that nothing was written.

### TC-14 — The panel is usable on a notched phone

- **Priority:** P3 — the automated layout test already measures five device shapes, two of them notched; this confirms the real `Screen.safeArea`.
- **Type:** Edge
- **Covers:** AC-18, NFR-06, spec MT-03
- **Depends on:** None
- **Preconditions:** Setup C — an Android build on a phone with a notch or punch-hole camera, held in landscape.
- **Test data:** any account with no faction, e.g. `normal5`
- **Steps:**
  1. Reach the faction panel.
  2. Look along every edge of the screen, and at the notch.
  3. Tap each of the four controls in turn: the Union of Fury half, the Alliance of Light half, Confirm, Back.
- **Expected Result:** Nothing is cut off or hidden behind the notch or the home indicator, and all four controls can be tapped comfortably without stretching or mis-hitting.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** A photo of the device showing the panel.
- **Notes:** This is the only case that needs a device build. It does not gate the ticket (spec §12).

### TC-15 — The panel fills the screen with no black bars

- **Priority:** P3 — the panel is meant to read full-screen, as Login does.
- **Type:** Edge
- **Covers:** AC-30, NFR-07
- **Depends on:** None
- **Preconditions:** Setup A or C. The faction panel open. In the Editor, set the Game view to a wide aspect such as 2778 × 1284.
- **Test data:** None
- **Steps:**
  1. Look at the left and right edges of the panel.
  2. Change the Game view aspect to a narrower one, such as 16:9, and look again.
- **Expected Result:** The edges show a soft, blurred continuation of the artwork at both aspects. There are no black bars, and the characters' heads and the faction blurbs are never cropped.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** A screenshot at each aspect.

### TC-16 — A disabled Confirm is still readable

- **Priority:** P3 — the disabled Confirm once rendered as an empty slab.
- **Type:** Edge
- **Covers:** AC-31, NFR-07, D-21
- **Depends on:** None
- **Preconditions:** Setup A or B. The faction panel just opened, **nothing** chosen yet.
- **Test data:** None
- **Steps:**
  1. Look at the **Confirm** button without tapping anything.
- **Expected Result:** The word "Confirm" is clearly legible on the dark bronze plate — not a dark smudge and not an apparently empty button.
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** A screenshot.

---

## 4. Coverage Map

| Requirement | What it requires | Case(s) | Checked by |
| --- | --- | --- | --- |
| FR-01 | Ask the server for the account's faction on entry | TC-01 | Manual |
| FR-02 | Route on the answer: panel, roster, or skip | TC-01, TC-04, TC-12 | Manual |
| FR-03 | The faction panel and its states | TC-06, TC-15, TC-16 | Manual |
| FR-04 | Confirm sends the choice; only the server's answer sets it | TC-02 | Manual |
| FR-05 | Change Faction while the account has no characters | TC-08, TC-09, TC-10 | Manual |
| FR-06 | The roster names the account's faction | — | §5 — nothing renders it |
| FR-07 | Opcodes and packets as data | — | §5 — automated |
| FR-08 | Fake servers answer the exchange | — | §5 — automated |
| FR-09 | The dev server answers from `PS_GameData` | TC-01, TC-02, TC-12 | Manual |
| AC-03 | Both halves shaded until one is chosen | TC-06 | Manual |
| AC-05 | Re-entry skips the panel | TC-03 | Manual |
| AC-06 | Change Faction opens on the current faction | TC-09 | Manual |
| AC-07 | Change Faction unavailable with characters | TC-10 | Manual |
| AC-13 | A dropped connection says "Cannot reach server" | TC-11 | Manual |
| AC-15 | Back returns to the origin, nothing sent | TC-07 | Manual |
| AC-18 | Touch targets and safe area | TC-14 | Manual (device) |
| AC-25 | Change Faction asks first; No changes nothing | TC-08 | Manual |
| AC-27 | No row and no characters → the panel | TC-01 | Manual |
| AC-28 | The choice is written and survives a restart | TC-02, TC-03 | Manual |
| AC-29 | A change is refused once characters exist | TC-10 | Manual (client half) |
| AC-30 | No black bars; blurred bleed | TC-15 | Manual |
| AC-31 | The disabled Confirm stays readable | TC-16 | Manual |
| EC-03 | Characters exist → refused with the message | TC-10 | Manual |
| EC-04 | Connection drops during the lookup | TC-11 | Manual |
| EC-09 | Back sends nothing | TC-07 | Manual |
| EC-13 | A database failure falls back to the roster | TC-12 | Manual |
| NFR-06 | 48 dp targets, 8 dp gaps, inside the safe area | TC-14 | Manual (device) |
| NFR-07 | Readable in both states; fills any aspect | TC-15, TC-16 | Manual |
| AC-01, AC-02, AC-04, AC-08, AC-09 – AC-12, AC-14, AC-16, AC-17, AC-19 – AC-22, AC-24, AC-26, AC-32 | — | — | §5 — automated or not observable |

**Coverage:** 28/45 requirements in scope have at least one manual case; the remaining 17 are listed in §5 with what covers them instead.

---

## 5. Not Manually Checkable

| Requirement | Why a person cannot check it | Covered instead by |
| --- | --- | --- |
| **FR-06, AC-20**, and the faction-text clauses of **AC-08** and **AC-21** | The spec says the roster's information panel names the faction, but `CharacterProfile.Faction` is rendered only by `CharacterInformationView:107`, and that component is in **no prefab and no scene**. Nothing shows the text in the running client, so a tester would be hunting for something that is not there. | The automated tests assert the **model** (`_screen.SelectedProfile.Faction`), not rendered text. **Not covered as a visible behaviour — worth a `/webkit-verify T00018 FR-06, AC-20` to decide whether the spec or the screen is wrong.** |
| AC-01, AC-02, AC-04, AC-12 | Expressed as request counts (`RequestCount("AccountFactionRequest") == 1`) and in-memory state, which a person cannot see. The visible halves of AC-01 and AC-02 are covered by TC-01 and TC-04. | `CharacterSelectFactionTests` |
| AC-09, AC-10, AC-11 | Need the server to be forced to answer `HasCharacters`, `InvalidFaction`, or an undefined code. The dev server answers from real data, so these cannot be produced by using the product. | `CharacterSelectFactionTests` (scripted fake) |
| AC-14 | Needs a malformed `[1, 7]` payload on the wire. | `FactionPacketTests`, `CharacterSelectFactionTests` |
| AC-16, AC-17 | Packet round-trips and a deliberately broken `opcodes.json`. | `FactionPacketTests`, `OpcodeTableTests` |
| AC-19, AC-22, AC-26, AC-32 | Inspect the prefab asset, its wiring, its sibling order and the backdrop's import settings — repository facts, not screen behaviour. | `ScreenPrefabTests`, `FactionSelectionLayoutTests` |
| AC-21, FR-08 | The Editor demo server's own branches. | `DemoServerFactionWalkTests` — automated on 2026-11-08, replacing the former manual MT-01 / MT-02 |
| AC-24 | Needs a server that stays connected and ignores the faction opcode. No current `ps_game.exe` answers it, so this is reachable only against a real server — which is spec Q-02, retired as a known limitation. | `CharacterSelectFactionTests` |
| AC-29 (server half) | Requires one account holding **both** a `UserMaxGrow` row and a character. No such account exists, and the real server cannot produce one without going through the panel first. TC-10 covers the client half. | `test_dev_server.py::test_an_account_with_characters_is_refused_without_writing`, plus the live `admin1` drive recorded in verify v1 §6 |
| design-review v1 #2 (ASTC) | A texture's compression format is invisible in the running game; it needs a build and a memory profile. | `FactionSelectionLayoutTests.TheBackdrop_IsAstcCompressedOnAndroid` |
| code-review v1 #1 (prefab owns the geometry) | Confirming it means editing the prefab and replaying — a developer action, not a product check. | `FactionSelectionLayoutTests.TheDeviceFit_NeverOverwritesWhatThePrefabAuthors` |
| NFR-01 – NFR-05 | Allocation budgets, round-trip counts and "no faction stored on the device" are measurements, not observations. | `FactionSelectionLayoutTests`, `CharacterSelectFactionTests`, verify v1 §4 |

---

## 6. Failures Observed

| Case | What happened | What was expected | Hand-off |
| --- | --- | --- | --- |
| — | — | — | — |

**Hand-off:** None — nothing has been run yet.

<!-- Run history -->
- v1 — 2026-11-08 — initial — ⏳ NOT RUN (16 cases written)
