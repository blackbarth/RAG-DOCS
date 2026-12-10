import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLLECTIONS_DIR = os.path.join(BASE_DIR, "data", "collections")
MODELS_DIR = os.path.join(BASE_DIR, "models")


def sanitize_collection_name(name: str) -> str:
    """Normaliza o nome da coleção para evitar caracteres inválidos e path traversal."""
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", (name or "").strip()).strip("-_")
    if not cleaned:
        raise ValueError("Nome de coleção inválido. Use letras, números, '-' ou '_'.")
    return cleaned


def get_collection_path(collection_name: str, sanitize: bool = False) -> str:
    """Retorna o caminho seguro da coleção dentro de COLLECTIONS_DIR."""
    name = sanitize_collection_name(collection_name) if sanitize else collection_name
    if not name or os.path.basename(name) != name or name in (".", ".."):
        raise ValueError("Nome de coleção inválido.")

    base = os.path.abspath(COLLECTIONS_DIR)
    target = os.path.abspath(os.path.join(base, name))
    if os.path.commonpath([base, target]) != base:
        raise ValueError("Caminho de coleção fora do diretório permitido.")
    return target


def list_collections() -> list[str]:
    """Lista os nomes das coleções disponíveis em ordem alfabética."""
    if not os.path.exists(COLLECTIONS_DIR):
        return []
    return sorted(
        d
        for d in os.listdir(COLLECTIONS_DIR)
        if os.path.isdir(os.path.join(COLLECTIONS_DIR, d))
    )
