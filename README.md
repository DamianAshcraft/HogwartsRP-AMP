# HogwartsRP-AMP 0.2.1 — release candidate

Custom Linux x86_64 AMP Generic template for ArcaneMP 1.19.3 and HMP Foundations 0.13.0. Target: AMP 2.8.0.12. Runtime integration on AMP has not yet been tested. Python 3, bash, wget, unzip and base64 must be available in the actual game execution environment (including any container).

## Install / upgrade

1. Stop the game and disable automatic restarts. Back up the entire instance and export its dedicated database. Keep the backup private. Do not stop Plesk or MariaDB.
2. Upload the contents of this archive to the root of `DamianAshcraft/HogwartsRP-AMP`, replacing the existing template files. Remove the obsolete `install-reference.sh` if present. Keep the repository and application UUIDs unchanged.
3. In ADS, fetch `DamianAshcraft/HogwartsRP-AMP:main` and upgrade the existing instance. The known ADS `-main` / `--main` path error is not fixed by this template. If it occurs, stop and resolve the ADS issue before proceeding; do not create a new instance or manually bump the installed version.
4. Run the application Update action before starting. This installs the embedded launcher and pinned binaries. Existing resource directories are skipped entirely; existing data files are not overwritten. This is intentionally not an automatic upgrade of modified Foundations resources. Back up binaries before updating; download integrity is checked by ZIP CRC, not a publisher signature. No database migrations are run by the installer itself; Foundations may run migrations on startup.
5. In AMP networking set the game address and port (normally 0.0.0.0 and 27015 TCP/UDP). Check Maximum Players. The launcher always uses these AMP values.
6. Review all settings in AMP. The new field names deliberately do not reuse old ambiguous settings. With Apply AMP Settings OFF, existing JSON values are retained (except game host, port and player limit); missing values receive template defaults. With it ON, every listed setting is applied from AMP. Enter all existing values you wish to retain, including package secret, token, gameplay and performance settings, before enabling. Blank optional fields clear their values when enabled. Database name, account and password must be entered. Keep Apply AMP Settings ON for normal panel management.
7. For migration from 0.2.0, rotate the dedicated database password if it was exposed as the game password, update the panel, and set a distinct game password. Do not rotate the package secret casually. Set either a package secret or server token. Use a separate database for test instances; never point two running servers at the same schema without explicit upstream support.
8. Start and inspect console. Expect `[HRP] Configuration validated; starting ArcaneMP` followed by the normal ArcaneMP readiness message. Confirm Foundations database authentication and resource startup separately. The launcher tests TCP reachability, not SQL authentication. Check external client connection, then stop and restart to verify persistence.

## Configuration design

No AutoMap entries. AMP passes uniquely named settings through environment variables to `hrp-launch.py`, installed from the embedded copy in the update manifest. The launcher validates values, merges only known keys into each JSON object, preserves unknown keys (including CurseForge mod arrays), backs up changed files under `server/.hrp-config-backups`, writes private files using atomic replacement, then replaces itself with the native server process. Console and quit behavior should therefore remain intact; verify in AMP. Environment variables are removed before launching ArcaneMP, but AMP itself may store settings in plaintext; restrict panel and filesystem access. Backups contain secrets; retain securely and prune manually. Numeric limits are conservative template policy, not documented engine maxima. IPv4 only. Port probe is advisory and cannot eliminate bind races. A failed validation blocks startup without changing JSON. Two-file replacement is not crash-atomic.

## Troubleshooting and rollback

If AMP fails to expand environment variables, execute the launcher, or locate the installed files, stop and report the redacted error. Do not dump environment variables or GenericModule.kvp with secrets. Verify Python is installed in the runtime environment. If the game port is still 3306, correct AMP networking before start. If database TCP is unreachable, verify actual native/container networking; do not expose MariaDB publicly. If authentication fails, check the dedicated database account and grants locally.

Rollback: stop game and AMP instance; restore the private instance backup and, if necessary, the matching database backup (this may discard subsequent game progress). Restore repository files from the previous Git commit. Do not merely decrement Meta.ConfigVersion. The launcher backup contains only changed JSON files, not a complete instance or database backup.

## Scope

No graphical CurseForge manager, resource editor, or masterlist name setting is implemented. Custom resource directories and gamemodes are preserved. No credentials are shipped. No changes are made to other AMP instances or database accounts. See CubeCoders Generic module documentation: https://github.com/CubeCoders/AMP/wiki/Configuring-the-'Generic'-AMP-module
