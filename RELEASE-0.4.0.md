# Arcane Legacy 0.4.0 — Testrelease

ConfigVersion 8, 55 AMP fields. Based on the supplied 0.3.0 launcher and Foundations 0.13.0 configuration shapes and source. No credentials or supplied resource code are redistributed. Existing AMP settings and game JSON are preserved by offline migration; launcher changes JSON on subsequent start. New settings are a subset, not a complete Foundations editor.

## Installation / Migration

1. Back up the local template repository and the test instance, including game JSON and database. Stop the test AMP instance (not just the game). Do not touch production.
2. Copy the files in this archive into `/home/amp/.ampdata/instances/ADS01/Plugins/ADSModule/DeploymentTemplates/LOCAL-HogwartsRP-main` as the amp user. Keep existing unrelated files. Run `python3 -m unittest discover -v` there.
3. As amp, run `python3 hrp-migrate.py HogwartsUpgradeTest01 --dry-run`, then `--apply` only on success. Existing versions 2, 3 and 7 supported. Port mismatch blocks migration. Save printed backup path. Start AMP and inspect configuration. Start game in open mode first.
4. Check token, database, port and resource logs. Verify `alrp-access` started. Do not enable restricted modes on a public server before negative tests. Rollback: stop AMP and run `python3 hrp-migrate.py HogwartsUpgradeTest01 --rollback /absolute/backup/path`. This restores AMP files only; restore game JSON and remove the new resource separately from your full backup if needed. No DB rollback is performed.

## Access control (experimental)

Open mode leaves native access unchanged; deny list applies ONLY in ticket modes. Native hmp-admin bans remain active. Manual/Discord/hybrid modes require a verified host account ID and a fresh join ticket. No client-reported Discord ID is trusted. The Discord user requests a ticket for a host account ID; actual possession is checked by the host at redemption. This is per-join authorization, NOT persistent account linking. No automatic account merging. Ticket files contain hashed filenames, expire after 120 seconds, and are atomically claimed; retries require a new ticket (including mod restart). The link is a bearer secret and Foundations documents unencrypted transport. Never post it publicly. Other ticket redeemers must not be installed in restricted modes. Native bans are checked by verified host identity before accepting the ticket, using the supplied 0.13.0 schema. Existing native bans continue to be enforced by hmp-admin. Discord API failures deny the ticket. Role removal affects new joins, not existing sessions. No automatic kick or live synchronization. Restricted mode depends on actual host support for verified accountId and tickets; older hosts may ignore required tickets. Live verification is mandatory.

Set public join address, manual allow/deny IDs (comma-separated, no spaces), and access mode in AMP. Restart game. For manual mode, as amp from template directory: `python3 alrp-discord.py --server /home/amp/.ampdata/instances/HogwartsUpgradeTest01/hogwarts-roleplay/server manual VERIFIED_HOST_ID`. Send link privately. Host account IDs must be obtained from a trusted host-side source, not a display name.

## Discord

Create a Discord application and bot, invite with bot and applications.commands scopes; no Administrator permission. Configure guild ID, whitelist role ID, bot token and public join address in AMP; restart game to write private config. Install discord.py in a dedicated virtualenv as amp (`python3 -m venv ~/alrp-venv; ~/alrp-venv/bin/pip install 'discord.py>=2.4,<3'`). Run as amp: `~/alrp-venv/bin/python alrp-discord.py --server /home/amp/.ampdata/instances/HogwartsUpgradeTest01/hogwarts-roleplay/server bot`. Use `/verify host_account_id` in Discord; response is ephemeral. Bot and game need access to the same private instance directory. Restart bot after changing token or guild. Do not expose AMP config or ticket directory. Bot is a foreground process; systemd deployment, persistent linking, moderation slash commands, and notifications are not implemented. Discord role is checked again via REST during redemption.

## Acceptance tests before production

Open mode startup; manual allowed/denied; no ticket; wrong host ID; expired/replayed ticket; native ban; Discord correct/missing role and API outage; client mod restart; resource startup failure; other redeemers absent; verify no-ticket connection is rejected even if access resource fails; verify actual accountId is proven. Confirm no secrets in logs. Test rollback. Do not advertise a restricted server as secure until these pass.

MafiaHub name is managed externally; server-token remains in AMP. No API sync implemented. Admin bootstrap optional, temporary access only; prefer verified staff groups. No live server or Discord API test was performed in the build environment.
