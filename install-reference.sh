#!/bin/bash
set -euo pipefail
umask 077
cd hogwarts-roleplay
mkdir -p server/resources server/data
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
wget -qO "$work/arcane.zip" 'https://api.mafiahub.dev/mods/da40b75a-7565-4e9f-8af4-4af34fe93a5f/builds/bd6e5823-9ee3-4984-a151-c08a9b03c73a/download'
unzip -tq "$work/arcane.zip"
unzip -jq "$work/arcane.zip" 'ArcaneMP-1.19.3/server-linux/*' -d "$work/bin"
wget -qO "$work/foundations.zip" 'https://github.com/arcane-mp/foundations/releases/download/v0.13.0/hmp-foundations-v0.13.0.zip'
unzip -tq "$work/foundations.zip"
unzip -q "$work/foundations.zip" -d "$work/f"
test -d "$work/f/hmp-foundations/resources"
test -d "$work/f/hmp-foundations/examples/config/data"
for f in ArcaneMPServer crashpad_handler libnode.so.147; do test -f "$work/bin/$f"; done
install -m 755 "$work/bin/ArcaneMPServer" "$work/bin/crashpad_handler" server/
install -m 644 "$work/bin/libnode.so.147" server/
cp -an "$work/f/hmp-foundations/resources/." server/resources/
cp -an "$work/f/hmp-foundations/examples/config/data/." server/data/
