# Fabrics Renewable Energy

Proyecto de datos de **energía renovable** sobre **Microsoft Fabric** y **OneLake**,
con arquitectura *medallion* (bronze → silver → gold). Gestionado con
[`uv`](https://docs.astral.sh/uv/) y la CLI oficial de Fabric (`fab`).

## Stack

| Herramienta | Uso |
|---|---|
| `uv` | Gestión de Python (3.12), venv y dependencias |
| `ms-fabric-cli` (`fab`) | Crear/explorar workspaces, lakehouses, tablas y jobs |
| `azure-storage-file-datalake` | Acceso a OneLake vía API ADLS Gen2 (Python) |
| `azure-identity` | Autenticación (interactiva / service principal / managed identity) |
| `fabric-cicd` | Despliegue de items de Fabric desde Git (CI/CD) |

## Estructura

```
.
├── main.py                         # Verificador de conexión a Fabric/OneLake
├── src/fabrics_renewable_energy/
│   ├── config.py                   # Carga de .env y settings
│   └── onelake.py                  # Cliente OneLake (listar items / Delta tables)
├── scripts/
│   ├── bootstrap_workspace.sh      # Crea workspace + lakehouse + bronze/silver/gold
│   └── explore.sh                  # Recorre el workspace con `fab`
├── notebooks/                      # Notebooks de Fabric (sincronizados)
├── fabric/                         # Definiciones de items para fabric-cicd
├── data/                           # Datos locales de muestra (gitignored)
└── .env.example                    # Plantilla de configuración
```

## Puesta en marcha

```bash
# 1) Dependencias (uv crea el venv con Python 3.12 automáticamente)
uv sync

# 2) Configuración
cp .env.example .env        # edita FABRIC_WORKSPACE, FABRIC_CAPACITY, etc.

# 3) Autenticación con Fabric
uv run fab auth login                       # interactivo (navegador)
# o, para CI/headless con service principal:
uv run fab auth login -u <client_id> -p <client_secret> -t <tenant_id>

# 4) Comprobar conexión a OneLake
uv run python main.py
```

## Comandos útiles de la CLI `fab`

```bash
uv run fab auth status                       # ¿estoy autenticado?
uv run fab ls                                # workspaces
uv run fab ls /Renewable-Energy.Workspace    # items del workspace
uv run fab mkdir /Renewable-Energy.Workspace/re_lakehouse.Lakehouse
uv run fab ls /Renewable-Energy.Workspace/re_lakehouse.Lakehouse/Tables
uv run fab job list -w /Renewable-Energy.Workspace
uv run fab config set mode interactive       # shell interactivo tipo navegación
```

Atajos del proyecto:

```bash
./scripts/bootstrap_workspace.sh   # crea workspace + lakehouse + capas medallion
./scripts/explore.sh               # recorre y lista el contenido actual
```

## Modelo de datos (medallion)

- **bronze** — datos crudos: generación solar/eólica, meteorología, precios de mercado.
- **silver** — limpios y conformados: series horarias por activo, unidades normalizadas.
- **gold** — KPIs: generación (MWh), *capacity factor*, CO₂ evitado, ingresos.

## Autenticación

`config.py` + `onelake.py` usan `azure-identity`:

1. **Interactiva** — tras `fab auth login` / `az login`, `DefaultAzureCredential` reutiliza la sesión.
2. **Service principal** — define `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET` en `.env`.
3. **Managed identity** — automático en cómputo de Azure.

> `.env` y `data/` están en `.gitignore`. Nunca commitees secretos.
