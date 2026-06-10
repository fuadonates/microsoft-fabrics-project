#!/usr/bin/env bash
# Exploración de un workspace de Fabric con la CLI `fab`.
# Requiere estar autenticado:  uv run fab auth login
set -euo pipefail
cd "$(dirname "$0")/.."

# Carga variables del .env si existe (FABRIC_WORKSPACE, FABRIC_LAKEHOUSE, ...).
[ -f .env ] && set -a && . ./.env && set +a
WS="${FABRIC_WORKSPACE:-Renewable-Energy}"
LH="${FABRIC_LAKEHOUSE:-re_lakehouse}"

run() { echo; echo "\$ fab $*"; uv run fab "$@"; }

run auth status
run ls                                   # workspaces visibles
run ls "/${WS}.Workspace"                # items del workspace
run ls "/${WS}.Workspace/${LH}.Lakehouse/Tables"   # Delta tables
run ls "/${WS}.Workspace/${LH}.Lakehouse/Files"     # archivos (bronze)
run job list -w "${WS}.Workspace" || true           # jobs programados
