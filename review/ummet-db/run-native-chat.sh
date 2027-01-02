#!/usr/bin/env bash
set -euo pipefail
# GitHub-hosted Ubuntu runner's installed PostgreSQL, separately initialized,
# private Unix socket only; never connect to any existing DB or credential.
bindir="$(pg_config --bindir)"
test -x "$bindir/initdb" && test -x "$bindir/pg_ctl"
base="$(mktemp -d /tmp/igpg-XXXXXXXX)"
chmod 700 "$base"
export PGHOST="$base" PGPORT=55439 PGDATABASE=ig_review IG_EPHEMERAL_TEST=1
unset PGUSER PGPASSWORD PGSERVICE PGSERVICEFILE PGOPTIONS PGHOSTADDR PGSSLMODE PGDATABASE_URL DATABASE_URL
trap '"$bindir/pg_ctl" -D "$base/db" -m immediate stop >/dev/null 2>&1 || true; rm -rf -- "$base"' EXIT
"$bindir/initdb" -D "$base/db" --no-locale --encoding=UTF8 --auth=trust >/dev/null
"$bindir/pg_ctl" -D "$base/db" -l "$base/server.log" -o "-F -k $base -h '' -p $PGPORT" -w start
"$bindir/createdb" --maintenance-db=postgres ig_review
python3 test-native-chat.py
