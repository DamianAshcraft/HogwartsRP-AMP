# HogwartsRP-AMP 0.2.2 — release candidate

Custom Linux x86_64 AMP Generic template for ArcaneMP 1.19.3 and HMP Foundations 0.13.0. Target: AMP 2.8.0.12. Launcher execution was observed for 0.2.1; 0.2.2 runtime integration is pending. Python 3, bash, wget, unzip and base64 must be available in the actual game execution environment (including any container).

## Install / upgrade

1. Stop the game and disable automatic restarts. Back up the entire instance and export its dedicated database. Keep the backup private. Do not stop Plesk or MariaDB.
2. Upload the contents of this archive to the root of `DamianAshcraft/HogwartsRP-AMP`, replacing the existing template files. Remove the obsolete `install-reference.sh` if present. Keep the repository and application UUIDs unchanged.
3. In ADS, fetch `DamianAshcraft/HogwartsRP-AMP:main` and upgrade the existing instance. The known ADS `-main` / `--main` path error is not fixed by this template. If it occurs, stop and resolve the ADS issue before proceeding; do not create a new instance or manually bump the installed version.
4. Run the application Update action before starting. This installs the embedded launcher and pinned binaries. Existing resource directories are skipped entirely; existing data files are not overwritten. This is intentionally not an automatic upgrade of modified Foundations resources. Back up binaries before updating; download integrity is checked by ZIP CRC, not a publisher signature. No database migrations are run by the installer itself; Foundations may run migrations on startup.
5. In AMP networking set the game address and port (normally 0.0.0.0 and 27015 TCP/UDP). Check Maximum Players. The launcher always uses these AMP values.
6. Review Hogwarts - Database before starting. The default name and account are hogwartsrp; use a different dedicated schema/account for test instances. Enter the actual database password. On first start, existing JSON values are preserved when panel values equal defaults; non-default panel values take precedence. Subsequent changes are tracked using a private panel snapshot. Blank password/token fields preserve existing values. Missing game password and package secret are generated privately on the first successful validation; retrieve them from server.json using a secure local editor, not the console. To explicitly change a migrated value to its default, first save and successfully start with another valid value, then select the default. Do not delete the snapshot casually.
7. For migration from 0.2.0, rotate the dedicated database password if it was exposed as the game password, update the panel, and set a distinct game password. Do not rotate the package secret casually. Set either a package secret or server token. Use a separate database for test instances; never point two running servers at the same schema without explicit upstream support.
8. Start and inspect console. Expect `[HRP] Configuration validated; starting ArcaneMP` followed by the normal ArcaneMP readiness message. Confirm Foundations database authentication and resource startup separately. The launcher tests TCP reachability, not SQL authentication. Check external client connection, then stop and restart to verify persistence.

## Configuration design

No AutoMap entries. AMP passes uniquely named settings through environment variables to `hrp-launch.py`, installed from the embedded copy in the update manifest. The launcher validates values, merges only known keys into each JSON object, preserves unknown keys (including CurseForge mod arrays), backs up changed files under `server/.hrp-config-backups`, writes private files using atomic replacement, then replaces itself with the native server process. Console and quit behavior should therefore remain intact; verify in AMP. Environment variables are removed before launching ArcaneMP, but AMP itself may store settings in plaintext; restrict panel and filesystem access. Backups contain secrets; retain securely and prune manually. Numeric limits are conservative template policy, not documented engine maxima. IPv4 only. Port probe is advisory and cannot eliminate bind races. A failed validation blocks startup without changing JSON. Two-file replacement is not crash-atomic.

## Troubleshooting and rollback

If AMP fails to expand environment variables, execute the launcher, or locate the installed files, stop and report the redacted error. Do not dump environment variables or GenericModule.kvp with secrets. Verify Python is installed in the runtime environment. If the game port is still 3306, correct AMP networking before start. If database TCP is unreachable, verify actual native/container networking; do not expose MariaDB publicly. If authentication fails, check the dedicated database account and grants locally.

Rollback: stop game and AMP instance; restore the private instance backup and, if necessary, the matching database backup (this may discard subsequent game progress). Restore repository files from the previous Git commit. Do not merely decrement Meta.ConfigVersion. The launcher backup contains only changed JSON files, not a complete instance or database backup.

## Scope

No graphical CurseForge manager, resource editor, or masterlist name setting is implemented. Custom resource directories and gamemodes are preserved. No credentials are shipped. No changes are made to other AMP instances or database accounts. See CubeCoders Generic module documentation: https://github.com/CubeCoders/AMP/wiki/Configuring-the-'Generic'-AMP-module

## Startup retries
AMP may retry a failed launcher five times. This release does not change AMP retry policy. Configure database credentials before starting; do not bypass validation. No database or account is automatically created. The panel snapshot contains password fingerprints and must remain private. Blank secrets cannot be cleared via the panel; use a secure offline JSON edit if necessary.

Internal ConfigVersion is 6 to supersede the earlier test versions 4 and 5. The ADS --main issue remains separate.

## 0.3.0 Content management (ConfigVersion 7)

Stop the game before importing or moving resources. Run the following as the AMP instance user, in the actual instance's `hogwarts-roleplay/server` directory (inside the container if needed). Do not use the production database for test instances.

```sh
python3 hrp-launch.py fetch-gamemodes
python3 hrp-launch.py list
python3 hrp-launch.py import /path/to/reviewed-resource.zip
python3 hrp-launch.py enable hrp-school
python3 hrp-launch.py disable hrp-school
```

The pinned optional gamemode download is explicit, not automatic. Its real archive layout and dependencies require live verification. Import supports a single top-level resource directory or a release containing `resources/<name>/package.json`. Imports are disabled by default; existing directories are never replaced. Configuration examples outside resources are not imported automatically: inspect upstream documentation and merge required data JSON manually. A package manifest alone does not establish ArcaneMP compatibility. Compile TypeScript and install dependencies in a trusted development environment before uploading; no npm scripts are executed by this manager. Only import trusted code and compatible assets. Custom scripts are not included as runnable examples because the runtime API must be verified first.

Use AMP Hogwarts - Resources Enable/Disable Resources fields with comma-separated directory names. Clear the opposite field before reversing a decision. Empty fields leave current activation unchanged. Core hmp resources cannot be toggled. CLI changes may be reversed by persistent AMP selections at next startup. Do not edit resources while running. Resource dependencies are not resolved automatically. Use `list` to see actual installed names. For a custom resource, use a unique `hrp-` directory and include the actual ArcaneMP package.json, built JS and any required assets (e.g. paks/). Keep source code in a separate repository. Back up resource directories before replacing custom versions manually. ZIP imports reject traversal, symlinks, duplicate paths and oversized archives; they do not sandbox scripts.

Hogwarts - Mods defaults to Preserve existing. Select Replace list and enter numeric CurseForge project IDs to explicitly replace `mod.curseforge.mods`; an empty replacement clears it. IDs are deduplicated and written as strings. No compatibility or version verification is performed by the launcher. Local client assets belong in compatible resource packages, not the CurseForge list. The map setting is removed from AMP and forced empty on launch; no map selection is claimed.

The new launcher is installed by AMP application Update after template upgrade. Existing AMP upgrade path bug is not fixed here. Tests are offline only; live AMP, optional archive download, resource API and CurseForge client behavior remain unverified. AMP may retry failed starts. No new database credentials are bundled.
