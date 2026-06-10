"""Cliente de OneLake vía la API ADLS Gen2.

OneLake expone un endpoint DFS compatible con Azure Data Lake Storage Gen2:
el "filesystem" es el workspace y los items (Lakehouse/Warehouse) son
directorios de primer nivel. Autenticación vía azure-identity:
- `DefaultAzureCredential` toma login interactivo de `az`/`fab`, env vars de
  service principal, o managed identity, en ese orden.
"""
from __future__ import annotations

from azure.identity import ClientSecretCredential, DefaultAzureCredential
from azure.storage.filedatalake import DataLakeServiceClient

from .config import Settings, load_settings


def get_credential(settings: Settings | None = None):
    """Devuelve una credencial de Azure.

    Usa el service principal si AZURE_CLIENT_* están definidos; si no, recurre
    a DefaultAzureCredential (login interactivo / managed identity).
    """
    settings = settings or load_settings()
    if settings.client_id and settings.client_secret and settings.tenant_id:
        return ClientSecretCredential(
            tenant_id=settings.tenant_id,
            client_id=settings.client_id,
            client_secret=settings.client_secret,
        )
    return DefaultAzureCredential()


def get_service_client(settings: Settings | None = None) -> DataLakeServiceClient:
    settings = settings or load_settings()
    return DataLakeServiceClient(
        account_url=settings.onelake_account_url,
        credential=get_credential(settings),
    )


def list_items(settings: Settings | None = None) -> list[str]:
    """Lista los items (directorios de primer nivel) del workspace en OneLake."""
    settings = settings or load_settings()
    svc = get_service_client(settings)
    fs = svc.get_file_system_client(settings.workspace)
    return [p.name for p in fs.get_paths(recursive=False)]


def list_tables(settings: Settings | None = None) -> list[str]:
    """Lista las Delta tables bajo <lakehouse>.Lakehouse/Tables."""
    settings = settings or load_settings()
    svc = get_service_client(settings)
    fs = svc.get_file_system_client(settings.workspace)
    prefix = f"{settings.lakehouse}.Lakehouse/Tables"
    return [p.name for p in fs.get_paths(path=prefix, recursive=False)]
