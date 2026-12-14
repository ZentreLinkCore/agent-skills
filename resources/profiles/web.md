# Web

Follow existing routing and state ownership. Keep server cache separate from transient UI. Check responsive layouts, focus, accessible forms, API failures, output escaping and bundle cost in browser tools.

- React — preserve hook order, effect cleanup and stable keys. Exercise rerenders and stale requests with the installed component runner.
- Vue — match the local API style, props and emits. Check reactive dependencies and watcher disposal. Use the installed Vue test utilities.
- Angular — respect dependency injection scopes, change detection and observable lifetimes. Use the workspace's ng test target.
- Next or Nuxt — verify server/client boundaries, hydration and private configuration.
- Use declared lint, typecheck and test scripts via the lockfile's manager. For Vite projects with sources in resources/ use node .agents/scripts/check-changed.mjs from the project root for changed files. It does not prove type or browser behavior.
