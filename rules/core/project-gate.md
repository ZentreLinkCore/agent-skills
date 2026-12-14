# Project gate

Resolve and state the project and affected component paths before generation. Use the [router](../rule-router.md) once. Keep ticket identity separate from stack detection. Prefer the explicit ticket path, then a verified existing specs/config key for the target. For a new project use a stable lowercase directory slug under .agents/specs/. Resolve collisions or ambiguous owners before writing. One cross-component ticket keeps one owner.

## 2. The differences that bite

Treat manifests, layout and PATH as hints. Verify architecture in a sibling, lockfile, entry point and CI. A dependency alone cannot identify a business project. Apply [existing project mappings](../conditional/legacy-projects.md) only to confirmed matching projects. Never infer database conventions from a UI framework.

## 3. True in every project

Preserve behavior and public contracts outside scope. Require explicit approval before destructive or irreversible operations. Never claim a test, visual check or runtime result without evidence.

## 4. Working discipline

Verify names and schemas at source. Search for generic equivalents in real paths before creating. Keep the smallest compatible diff and existing notes. Validate affected components first, then their consumers.
