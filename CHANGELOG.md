# Changelog

## 0.2.2 (ConfigVersion 6)
- Generate missing game password and package secret on successful first configuration.
- Default database name and user; require real database credentials.
- Replace apply switch with migration-aware panel change tracking.
- Prefix menu categories and replace unsupported network/activity icons with settings.
- Preserve unknown JSON keys and existing resources.
- AMP retry behavior and ADS upgrade bug remain unresolved.

# Changelog

## 0.2.1 (AMP config version 3) — release candidate
- Remove cross-file AutoMap; use isolated environment settings and validated launcher.
- Add descriptions, keywords, categories, numeric limits and masked credential inputs.
- Preserve unknown JSON keys and existing resource directories; add private config backups.
- Block invalid ports, shared passwords, incomplete database configuration and unreachable TCP endpoints.
- Retain pinned upstream versions and existing UUIDs.
- Require explicit opt-in to apply all panel settings during migration.
- Known limitation: ADS repository upgrade path bug remains external to template; AMP runtime testing pending.

## 0.2.0 (config version 2)
- Added database settings; cross-file AutoMap collision discovered.

## 0.1.0 (config version 1)
- Initial ArcaneMP and Foundations installation and console integration.

## 0.3.0 — Content & Resource Management
- ConfigVersion 7; preserve existing template and repository IDs.
- Explicit CurseForge list management; preserve existing by default.
- Offline resource ZIP import, inventory, enable/disable, optional pinned gamemode download.
- AMP resource activation fields; protect core Foundations and existing custom files.
- Remove reserved map input; add content tests and operator instructions.
- Live integration pending; no claim of AMP upgrade bug resolution.
