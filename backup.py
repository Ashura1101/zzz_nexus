#!/usr/bin/env python
"""
Mini sistema de backup para zzz_nexus.
Uso: python backup.py [comando] [argumentos]

Comandos:
  create [nombre]   - Crear un backup del proyecto
  list              - Listar backups disponibles
  restore <nombre>  - Restaurar un backup
  delete <nombre>   - Eliminar un backup

Ejemplos:
  python backup.py create antes-de-experimento
  python backup.py list
  python backup.py restore antes-de-experimento
"""

import os
import sys
import shutil
import zipfile
import datetime
from pathlib import Path

# ─── Configuración ───────────────────────────────────────────────────────────

PROJECT_DIR = Path(__file__).parent.resolve()
BACKUP_DIR = PROJECT_DIR / "backups"

# Patrones de archivos/carpetas a EXCLUIR del backup
EXCLUDE_PATTERNS = {
    "__pycache__",
    "*.pyc",
    "*.pyo",
    ".git",
    ".gitignore",
    ".gitattributes",
    "backups",
    "backup.py",
    "venv",
    ".venv",
    ".env",
    "node_modules",
    ".DS_Store",
    "Thumbs.db",
    "*.db.sqlite3",
    "*.db",
}

# ─── Utilidades ──────────────────────────────────────────────────────────────

def should_exclude(name: str) -> bool:
    """Verifica si un archivo/carpeta debe ser excluido."""
    for pattern in EXCLUDE_PATTERNS:
        if pattern.startswith("*.") and name.endswith(pattern[1:]):
            return True
        if name == pattern:
            return True
    return False


def get_backups() -> list[tuple[str, Path, datetime.datetime]]:
    """Retorna lista de (nombre, ruta, fecha) de backups ordenados por fecha."""
    if not BACKUP_DIR.exists():
        return []

    backups = []
    for f in sorted(BACKUP_DIR.iterdir()):
        if f.is_dir() and (f / "backup_info.txt").exists():
            try:
                info = (f / "backup_info.txt").read_text(encoding="utf-8")
                fecha_str = info.split("Fecha:")[1].split("\n")[0].strip()
                fecha = datetime.datetime.strptime(fecha_str, "%Y-%m-%d %H:%M:%S")
                backups.append((f.name, f, fecha))
            except (IndexError, ValueError):
                backups.append((f.name, f, datetime.datetime.fromtimestamp(f.stat().st_mtime)))
        elif f.suffix in (".zip", ".7z"):
            backups.append((f.stem, f, datetime.datetime.fromtimestamp(f.stat().st_mtime)))
    # Ordenar por fecha descendente
    backups.sort(key=lambda x: x[2], reverse=True)
    return backups


def format_size(size_bytes: int) -> str:
    """Formatea bytes a KB/MB."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / 1024 ** 2:.1f} MB"


# ─── Comandos ────────────────────────────────────────────────────────────────

def cmd_create(nombre: str | None = None) -> None:
    """Crea un backup completo del proyecto."""
    if nombre is None:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre = f"backup_{timestamp}"

    backup_path = BACKUP_DIR / nombre
    if backup_path.exists():
        print(f"❌ Ya existe un backup con el nombre '{nombre}'.")
        sys.exit(1)

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    print(f"📦 Creando backup: {nombre}")
    print(f"📂 Origen: {PROJECT_DIR}")
    print(f"🎯 Destino: {backup_path}")
    print()

    # Crear directorio del backup
    backup_path.mkdir(parents=True, exist_ok=True)

    # Copiar archivos excluyendo patrones
    archivos_copiados = 0
    for item in PROJECT_DIR.iterdir():
        if should_exclude(item.name):
            continue
        if item.is_dir():
            dest = backup_path / item.name
            shutil.copytree(item, dest, ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc", "*.pyo"
            ))
            archivos_copiados += 1
        else:
            shutil.copy2(item, backup_path / item.name)
            archivos_copiados += 1

    # Crear archivo de información
    info_lines = [
        "=== INFORME DEL BACKUP ===",
        f"Nombre: {nombre}",
        f"Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Origen: {PROJECT_DIR}",
        f"Archivos/Dirs copiados: {archivos_copiados}",
        "=" * 40,
    ]
    (backup_path / "backup_info.txt").write_text("\n".join(info_lines), encoding="utf-8")

    # Comprimir
    zip_path = BACKUP_DIR / f"{nombre}.zip"
    print(f"🗜️ Comprimiendo a {zip_path.name}...")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(backup_path):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(backup_path.parent)
                zf.write(file_path, arcname)

    # Eliminar el directorio sin comprimir
    shutil.rmtree(backup_path)

    size = format_size(zip_path.stat().st_size)
    print()
    print(f"✅ Backup creado exitosamente: {zip_path.name} ({size})")


def cmd_list() -> None:
    """Lista todos los backups disponibles."""
    backups = get_backups()

    if not backups:
        print("📭 No hay backups disponibles.")
        print(f"   Usa: python backup.py create <nombre>")
        return

    print(f"📋 Backups disponibles ({len(backups)}):")
    print("-" * 70)
    print(f"{'NOMBRE':<30} {'FECHA':<20} {'TAMAÑO':<10}")
    print("-" * 70)

    for nombre, ruta, fecha in backups:
        size = format_size(ruta.stat().st_size)
        fecha_str = fecha.strftime("%Y-%m-%d %H:%M:%S")
        print(f"{nombre:<30} {fecha_str:<20} {size:<10}")


def cmd_restore(nombre: str) -> None:
    """Restaura un backup."""
    backups = get_backups()
    backup_map = {b[0]: b[1] for b in backups}

    if nombre not in backup_map:
        print(f"❌ No se encontró el backup '{nombre}'.")
        print("   Backups disponibles:")
        for b in backups:
            print(f"   - {b[0]}")
        sys.exit(1)

    ruta_backup = backup_map[nombre]

    print(f"⚠️  VAS A RESTAURAR EL BACKUP: {nombre}")
    print(f"📅 Fecha: {datetime.datetime.fromtimestamp(ruta_backup.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📂 Esto SOBREESCRIBIRÁ los archivos actuales del proyecto.")
    print()
    confirmacion = input("¿Estás seguro? Escribe 'SI' para confirmar: ")

    if confirmacion != "SI":
        print("❌ Restauración cancelada.")
        sys.exit(0)

    if ruta_backup.suffix == ".zip":
        # Extraer zip a temp
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            with zipfile.ZipFile(ruta_backup, "r") as zf:
                zf.extractall(tmpdir)
            extracted = Path(tmpdir) / nombre
            if not extracted.exists():
                # Puede que los archivos estén directamente en tmpdir
                extracted = Path(tmpdir)

            # Restaurar archivos
            _restore_from_dir(extracted)
    else:
        _restore_from_dir(ruta_backup)

    print()
    print(f"✅ Backup '{nombre}' restaurado exitosamente.")


def _restore_from_dir(source_dir: Path) -> None:
    """Restaura archivos desde un directorio fuente al proyecto."""
    for item in source_dir.iterdir():
        if item.name == "backup_info.txt":
            continue
        dest = PROJECT_DIR / item.name

        if item.is_dir():
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(item, dest)
            print(f"   📁 Restaurado directorio: {item.name}")
        else:
            shutil.copy2(item, dest)
            print(f"   📄 Restaurado archivo: {item.name}")


def cmd_delete(nombre: str) -> None:
    """Elimina un backup."""
    backups = get_backups()
    backup_map = {b[0]: b[1] for b in backups}

    if nombre not in backup_map:
        print(f"❌ No se encontró el backup '{nombre}'.")
        sys.exit(1)

    ruta = backup_map[nombre]

    confirmacion = input(f"¿Eliminar el backup '{nombre}' ({format_size(ruta.stat().st_size)})? Escribe 'SI' para confirmar: ")
    if confirmacion != "SI":
        print("❌ Eliminación cancelada.")
        sys.exit(0)

    if ruta.is_dir():
        shutil.rmtree(ruta)
    else:
        ruta.unlink()

    print(f"✅ Backup '{nombre}' eliminado.")


# ─── Main ────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)

    comando = sys.argv[1]

    if comando == "create":
        nombre = sys.argv[2] if len(sys.argv) > 2 else None
        cmd_create(nombre)
    elif comando == "list":
        cmd_list()
    elif comando == "restore":
        if len(sys.argv) < 3:
            print("❌ Uso: python backup.py restore <nombre>")
            sys.exit(1)
        cmd_restore(sys.argv[2])
    elif comando == "delete":
        if len(sys.argv) < 3:
            print("❌ Uso: python backup.py delete <nombre>")
            sys.exit(1)
        cmd_delete(sys.argv[2])
    else:
        print(f"❌ Comando desconocido: '{comando}'")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()