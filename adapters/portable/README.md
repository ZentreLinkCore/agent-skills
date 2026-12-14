# AgentCore portable entry

[AGENTS.md](AGENTS.md) is the source for the project root entry. Its links resolve from the installed project root. Keep this file an index. Place shared instructions in [rules](../../rules/) and executable procedures in [skills](../../skills/).

The [installer](../../scripts/install.py) creates the root entry when missing and links Claude skills and always-on rules directly to the canonical files. It preserves existing files and reports conflicts. For provider discovery and upgrades see [routing](../../docs/routing.md).
