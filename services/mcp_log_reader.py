from __future__ import annotations

from pathlib import Path

from config.settings import settings

DEFAULT_MCP_LOGS_DIR = Path(
    r"C:\Users\E2827625\Innovation_project\APM.DataScience.InnovationProjects\Sabbir\AVA\mcp-servers\logs"
)
LOG_FILE_PATTERN = "asset-template-mcp-*.log"


def _resolver_carpeta_logs(logs_dir: Path | str | None) -> Path:
    if logs_dir is not None:
        return Path(logs_dir)

    config_dir = getattr(settings, "MCP_LOGS_ROOT", None)
    if config_dir:
        return Path(config_dir)

    return DEFAULT_MCP_LOGS_DIR


def _filtrar_lineas(
    lineas: list[str],
    run_id: str | None = None,
    max_lineas: int | None = None,
) -> list[str]:
    resultado = lineas
    if run_id:
        coincidencias = [ln for ln in resultado if run_id in ln]
        if coincidencias:
            resultado = coincidencias

    if max_lineas is not None and max_lineas > 0:
        resultado = resultado[-max_lineas:]

    return resultado


def obtener_ultimo_log(
    logs_dir: Path | str | None = None,
    run_id: str | None = None,
    max_lineas: int | None = None,
) -> tuple[Path, str]:
    """Busca el archivo de log más reciente en la carpeta de logs de MCP y devuelve (ruta, contenido)."""
    carpeta = _resolver_carpeta_logs(logs_dir)
    if not carpeta.exists():
        raise FileNotFoundError(f"No existe la carpeta de logs de MCP: {carpeta}")

    archivos = [
        ruta
        for ruta in carpeta.glob(LOG_FILE_PATTERN)
        if ruta.is_file()
    ]
    if not archivos:
        raise FileNotFoundError(
            f"No se encontraron archivos '{LOG_FILE_PATTERN}' en '{carpeta}'."
        )

    ultimo_log = max(archivos, key=lambda ruta: ruta.stat().st_mtime)
    lineas = ultimo_log.read_text(encoding="utf-8", errors="replace").splitlines()
    lineas_filtradas = _filtrar_lineas(lineas, run_id=run_id, max_lineas=max_lineas)

    return ultimo_log, "\n".join(lineas_filtradas)