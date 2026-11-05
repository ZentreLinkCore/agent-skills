# Refactor Login & Character Select UI Architecture

## Objective

Refactor the existing Login and Character Select implementation into a modern Unity UI architecture that is easy to edit, maintain, and extend.

The current implementation appears to be largely procedural/code-driven, where UI is created or managed through scripts during runtime. This makes visual editing difficult and causes issues such as duplicated UI, runtime-instantiated screens, and Scene changes not being reflected during Play Mode.

The goal is to migrate to a Unity Editor-first workflow.

---

# Before Making Changes

Perform a full analysis of the existing implementation.

Identify:

- How Login UI is currently created.
- How Character Select UI is currently created.
- Whether UI is generated entirely from C#.
- Whether Prefabs are instantiated at runtime.
- Whether duplicate UI is created.
- Whether multiple UI systems coexist.
- Whether old procedural UI can be safely removed.
- Any unused scripts, prefabs, assets, or managers related to the old UI implementation.

Produce a migration plan before modifying code.

Do not delete anything unless you confirm it is no longer referenced.

---

# Target Architecture

```text
Login Scene
      │
      ▼
Character Select Scene
```

---

# Login Scene

Contains a Unity Canvas.

Canvas

```text
Canvas
├── LoginScreen.prefab
├── ServerSelection.prefab
├── Popup.prefab
├── LoadingOverlay.prefab
└── ToastNotification.prefab
```

Responsibilities:

- Username
- Password
- Remember Me
- Server Selection
- Login
- Validation
- Error Messages
- Navigate to Character Select

The visual layout must be created inside the Unity Editor.

No runtime-generated static UI.

---

# Character Select Scene

Contains

```text
Character Select Scene
├── Environment
├── Camera
├── Lighting
├── Character Spawn Points
└── Canvas
```

Canvas

```text
Canvas
├── CharacterSelectionUI.prefab
├── CharacterSlot.prefab
├── CharacterInformation.prefab
├── CharacterActions.prefab
├── Popup.prefab
└── LoadingOverlay.prefab
```

Responsibilities

- Display character list
- Create Character
- Delete Character
- Select Character
- Enter Game
- Logout

Only CharacterSlot should be generated dynamically from server data.

The rest of the layout must be Editor-created.

---

# Refactoring Rules

Move every static visual element into Unity Canvas + Prefabs.

Do not recreate buttons, panels, images, labels, or layouts through C#.

Move runtime UI creation into reusable Prefabs.

Use C# only for:

- Authentication
- API communication
- Button events
- Scene navigation
- Character loading
- CharacterSlot generation
- State management
- Show/Hide UI

---

# Prefab Structure

```text
Prefabs
└── UI
    ├── Login
    │   ├── LoginScreen.prefab
    │   └── ServerSelection.prefab
    │
    ├── CharacterSelect
    │   ├── CharacterSelectionUI.prefab
    │   ├── CharacterSlot.prefab
    │   ├── CharacterInformation.prefab
    │   └── CharacterActions.prefab
    │
    └── Common
        ├── Popup.prefab
        ├── LoadingOverlay.prefab
        └── ToastNotification.prefab
```

---

# Script Responsibilities

Each script should have a single responsibility.

Examples

```text
LoginController
CharacterSelectionController
AuthenticationService
CharacterService
SceneLoader
PopupController
LoadingOverlayController
```

Avoid large "god classes."

---

# Prevent Current Problems

During refactoring, explicitly check for:

- Duplicate UI creation.
- Runtime Instantiate() of static UI.
- Duplicate Canvases.
- Duplicate EventSystems.
- Multiple Login UI instances.
- Multiple Character Select UI instances.
- Old procedural UI still executing.
- Scene objects being replaced at runtime.
- Prefab instances not being used.
- Scene changes ignored because runtime objects overwrite them.
- Unused legacy scripts.
- Unused prefabs.
- Unused assets.
- Broken references.

If these are found:

- Explain why they exist.
- Migrate to the new architecture.
- Remove the legacy implementation only after confirming it is unused.

---

# Folder Structure

```text
Assets
├── Scenes
│   ├── Login
│   └── CharacterSelect
│
├── Prefabs
│   └── UI
│
├── Scripts
│   ├── UI
│   ├── Authentication
│   ├── Characters
│   ├── Networking
│   └── Utilities
```

---

# Expected Outcome

After the refactor:

- Login and Character Select are fully editable inside the Unity Editor.
- Designers can move buttons, images, and panels without touching C#.
- Scene changes are immediately reflected during Play Mode.
- Static UI is no longer generated through code.
- Runtime only generates dynamic content such as Character Slots.
- Duplicate UI creation is eliminated.
- Legacy procedural UI is safely removed if no longer required.
- Code is cleaner, modular, and easier to maintain.

The final solution should follow Unity best practices, prioritize maintainability over clever implementations, and preserve all existing functionality while simplifying future UI development.