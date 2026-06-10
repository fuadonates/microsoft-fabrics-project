"""Punto de entrada: comprueba la conexión a Fabric/OneLake y lista el contenido.

Uso:
    uv run python main.py          # resumen de configuración + items de OneLake
"""
from __future__ import annotations

from fabrics_renewable_energy.config import load_settings
from fabrics_renewable_energy.onelake import list_items, list_tables


def main() -> None:
    s = load_settings()
    print("── Configuración del proyecto ──")
    print(f"  Workspace : {s.workspace}")
    print(f"  Lakehouse : {s.lakehouse}")
    print(f"  Capacity  : {s.capacity or '(sin definir)'}")
    print(f"  OneLake   : {s.onelake_account_url}")
    print(f"  Auth      : {'service principal' if s.client_id else 'interactivo/managed'}")
    print(f"  Ruta LH   : {s.lakehouse_path}")

    print("\n── OneLake: items del workspace ──")
    try:
        for name in list_items(s):
            print(f"  • {name}")
        print("\n── Delta tables en el lakehouse ──")
        for name in list_tables(s):
            print(f"  • {name}")
    except Exception as exc:  # noqa: BLE001 — mensaje guía para el usuario
        print(f"  ⚠ No se pudo conectar a OneLake: {exc}")
        print("  → Autentícate primero:  uv run fab auth login")
        print("    o define AZURE_CLIENT_ID/SECRET/TENANT en .env")


if __name__ == "__main__":
    main()
