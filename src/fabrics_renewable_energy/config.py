"""Carga de configuración desde variables de entorno / archivo .env.

Sin dependencias extra: parsea `.env` manualmente si está presente.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"


def _load_env_file(path: Path = ENV_FILE) -> None:
    """Carga pares KEY=VALUE de un .env sin pisar variables ya definidas."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip().strip('"').strip("'")
        if not value:
            # Omitir claves vacías: exportarlas rompe EnvironmentCredential de Azure.
            continue
        os.environ.setdefault(key.strip(), value)


@dataclass(frozen=True)
class Settings:
    workspace: str
    lakehouse: str
    capacity: str | None
    tenant_id: str | None
    client_id: str | None
    client_secret: str | None
    onelake_account_url: str

    @property
    def lakehouse_path(self) -> str:
        """Ruta OneLake del lakehouse: abfss://<workspace>@onelake.../​<lakehouse>.Lakehouse"""
        host = self.onelake_account_url.replace("https://", "")
        return f"abfss://{self.workspace}@{host}/{self.lakehouse}.Lakehouse"


def load_settings() -> Settings:
    _load_env_file()
    return Settings(
        workspace=os.environ.get("FABRIC_WORKSPACE", "Renewable-Energy"),
        lakehouse=os.environ.get("FABRIC_LAKEHOUSE", "re_lakehouse"),
        capacity=os.environ.get("FABRIC_CAPACITY") or None,
        tenant_id=os.environ.get("AZURE_TENANT_ID") or None,
        client_id=os.environ.get("AZURE_CLIENT_ID") or None,
        client_secret=os.environ.get("AZURE_CLIENT_SECRET") or None,
        onelake_account_url=os.environ.get(
            "ONELAKE_ACCOUNT_URL", "https://onelake.dfs.fabric.microsoft.com"
        ),
    )
