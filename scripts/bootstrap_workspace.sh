#!/usr/bin/env bash
# Crea el workspace + lakehouse + estructura medallion para el proyecto.
# Requiere autenticación y una capacity asignable:  uv run fab auth login
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f .env ] && set -a && . ./.env && set +a
WS="${FABRIC_WORKSPACE:-Renewable-Energy}"
LH="${FABRIC_LAKEHOUSE:-re_lakehouse}"
CAP="${FABRIC_CAPACITY:-}"

if [ -z "$CAP" ]; then
  echo "⚠ Define FABRIC_CAPACITY en .env (nombre o GUID de una capacity) antes de crear el workspace." >&2
  exit 1
fi

fab() { uv run fab "$@"; }

# 1) Workspace (idempotente: -P actualiza si existe)
fab mkdir "/${WS}.Workspace" -P "capacityName=${CAP}"

# 2) Lakehouse con esquemas habilitados
fab mkdir "/${WS}.Workspace/${LH}.Lakehouse"

# 3) Carpetas medallion bajo Files (zona raw/bronze para landing)
for layer in bronze silver gold; do
  fab mkdir "/${WS}.Workspace/${LH}.Lakehouse/Files/${layer}" || true
done

echo "✓ Workspace '${WS}' y lakehouse '${LH}' listos (bronze/silver/gold)."
fab ls "/${WS}.Workspace"
