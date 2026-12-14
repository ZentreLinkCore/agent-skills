# Backend

Trace the request or worker through actual validation, authorization, service and persistence boundaries. Preserve error formats, idempotency, transactions and tenant scope. Test denied access, invalid data and simultaneous operations.

- Laravel — inspect middleware and route bindings with php artisan route:list. Check affected PHP with php -l and run php artisan test --filter=<case> against disposable storage.
- Node.js — follow the installed router and async error conventions. Check event loop blocking and resource cleanup. Use declared tests or node --test <file> for native suites.
- Confirm contracts with consumers and inspect query counts before optimization.
