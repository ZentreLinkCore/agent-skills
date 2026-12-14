# AgentCore architecture

The project root owns application code. The separate `.agents/` checkout holds the framework and its project records.

```text
.agents/
├── AGENTS.md                 Agent index and workflow ownership
├── README.md                 Human entry point
├── setup.sh                  Installer entry
├── adapters/portable/        Source of the project AGENTS.md
├── rules/
│   ├── core/                 Always-on safeguards
│   ├── conditional/          Procedures selected by task
│   ├── context-budget.md
│   └── rule-router.md
├── skills/
│   ├── engineering/
│   │   ├── SKILL.md
│   │   ├── references/       Shared domain guidance
│   │   └── scripts/          Python, Node and Unity tools
│   └── webkit-*/             One discoverable folder per workflow
├── resources/
│   ├── profiles/             Stack and platform conventions
│   └── templates/            Reusable document formats
├── scripts/                  Installer and existing CLI launchers
├── tests/                    Framework regression tests
├── docs/                     Framework documentation
├── config/                   Per-project settings
├── specs/                    Project tickets and legacy specs
└── workspace/
    ├── blueprints/           Product specifications
    ├── definitions/          Feature background
    ├── guides/               Published feature guides and product docs
    ├── migrations/           Cross-project migration contracts
    └── reports/              Archived and unticketed reports
```

## Where changes belong

| Need | Edit |
| --- | --- |
| Change how a provider enters the project | [Portable entry](../adapters/portable/) or [installer](../scripts/install.py) |
| Change stage ownership or shared gates | [Skill protocol](../rules/conditional/skill-protocol.md) |
| Change a workflow | Its folder under [skills](../skills/) |
| Add stack support | [Profiles](../resources/profiles/), [detection](../skills/engineering/scripts/components.py) and a [test](../tests/) |
| Add a reusable diagnostic | [Engineering scripts](../skills/engineering/scripts/) and the [skill contract](../skills/engineering/SKILL.md) |
| Change document structure | [Templates](../resources/templates/) and the corresponding workflow |
| Record a ticket decision | The owning ticket under `specs/<project>/T#####/` |

Skills and the six always-on files retain their discovery paths. Providers share the same workflow definitions. Use the [router](../rules/rule-router.md) to load only the required resources. Read a project's records only when that project is in scope. Ticket reports stay beside the spec and plan. The local Git handoff remains outside tracked records.

## Upgrading existing paths

| Earlier path | Current path |
| --- | --- |
| `claude-adapter/` | `adapters/portable/` |
| `profiles/` | `resources/profiles/` |
| `template/` | `resources/templates/` |
| `blueprint/` | `workspace/blueprints/` |
| `definition/` | `workspace/definitions/` |
| Product files in `docs/` | `workspace/guides/` |
| `migrations/` | `workspace/migrations/` |
| `reports/` | `workspace/reports/` |

Update external bookmarks or scripts that use earlier paths. For local records outside version control, check for conflicts before moving them. Keep custom root instructions and merge any needed changes from the portable entry. Ticket IDs, project configuration, CLI launchers and workflow names stay unchanged.
