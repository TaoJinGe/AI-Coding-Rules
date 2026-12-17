## 11. Backend, build and interfaces (when applicable)

- Separate local administration, build tools, frontend and business backend responsibilities where present; separate unrelated build, UI, API, configuration, data processing and third-party integrations. Follow actual architecture; do not force extra layers.
- Apply section 4 to large modules; protect contracts, data/state and permissions. Verify relevant API paths, parameters and response structures, migrations and builds; do not expose sensitive data.
- Use actual source and build processes; do not edit vendor/generated outputs by default.

- Check real configuration, build, preview and deployment dependencies. Do not migrate existing code just to match framework layout.
- Do not hardcode actual balances, prices, task IDs, temporary image URLs, interface credentials or other runtime/sensitive values in public content or commits; use the correct data source.
