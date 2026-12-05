#!/usr/bin/env sh
set -eu
cd "$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
if [ -z "${GENESCOPE_AGENT_PROVIDER:-}" ] && [ -z "${GENESCOPE_AGENT_MODEL:-}" ]; then
  export GENESCOPE_AGENT_PROVIDER=adaptive
fi
exec sh ./start_local.sh "$@"
