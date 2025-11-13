"""
Módulo de persistência para leitura e escrita dos arquivos CSV utilizados
pela aplicação.
"""

from __future__ import annotations

import csv
import os
from pathlib import Path
from typing import Dict, Iterable, List

BASE_DIR = Path(__file__).resolve().parent
USUARIOS_CSV = BASE_DIR / "usuarios.csv"
TAREFAS_CSV = BASE_DIR / "tarefas.csv"

USUARIO_FIELDS = ["id", "nome", "email"]
TAREFA_FIELDS = ["id", "titulo", "descricao", "status", "usuario_id"]


def _ensure_file(path: Path, headers: Iterable[str]) -> None:
    """
    Garante que o arquivo exista com os cabeçalhos corretos.
    """
    if path.exists():
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=list(headers))
        writer.writeheader()


def load_usuarios() -> List[Dict[str, str]]:
    """
    Carrega a lista de usuários do arquivo CSV.
    """
    _ensure_file(USUARIOS_CSV, USUARIO_FIELDS)

    with USUARIOS_CSV.open(encoding="utf-8", newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        usuarios: List[Dict[str, str]] = []
        for row in reader:
            if not row.get("id"):
                # ignora linhas malformadas
                continue
            usuarios.append(
                {
                    "id": int(row["id"]),
                    "nome": row.get("nome", "").strip(),
                    "email": row.get("email", "").strip(),
                }
            )
    return usuarios


def save_usuarios(usuarios: Iterable[Dict[str, object]]) -> None:
    """
    Persiste a lista de usuários no arquivo CSV.
    """
    _ensure_file(USUARIOS_CSV, USUARIO_FIELDS)

    with USUARIOS_CSV.open("w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=USUARIO_FIELDS)
        writer.writeheader()
        for usuario in usuarios:
            writer.writerow(
                {
                    "id": int(usuario["id"]),
                    "nome": usuario.get("nome", "").strip(),
                    "email": usuario.get("email", "").strip(),
                }
            )


def load_tarefas() -> List[Dict[str, object]]:
    """
    Carrega a lista de tarefas do arquivo CSV.
    """
    _ensure_file(TAREFAS_CSV, TAREFA_FIELDS)

    with TAREFAS_CSV.open(encoding="utf-8", newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        tarefas: List[Dict[str, object]] = []
        for row in reader:
            if not row.get("id"):
                continue

            usuario_id_raw = row.get("usuario_id", "").strip()
            usuario_id = None
            if usuario_id_raw and usuario_id_raw.lower() != "none":
                try:
                    usuario_id = int(usuario_id_raw)
                except ValueError:
                    usuario_id = None

            tarefas.append(
                {
                    "id": int(row["id"]),
                    "titulo": row.get("titulo", "").strip(),
                    "descricao": row.get("descricao", "").strip(),
                    "status": row.get("status", "").strip() or "A Fazer",
                    "usuario_id": usuario_id,
                }
            )
    return tarefas


def save_tarefas(tarefas: Iterable[Dict[str, object]]) -> None:
    """
    Persiste a lista de tarefas no arquivo CSV.
    """
    _ensure_file(TAREFAS_CSV, TAREFA_FIELDS)

    with TAREFAS_CSV.open("w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=TAREFA_FIELDS)
        writer.writeheader()
        for tarefa in tarefas:
            usuario_id = tarefa.get("usuario_id")
            writer.writerow(
                {
                    "id": int(tarefa["id"]),
                    "titulo": tarefa.get("titulo", "").strip(),
                    "descricao": tarefa.get("descricao", "").strip(),
                    "status": tarefa.get("status", "").strip() or "A Fazer",
                    "usuario_id": "" if usuario_id is None else int(usuario_id),
                }
            )


__all__ = [
    "load_usuarios",
    "save_usuarios",
    "load_tarefas",
    "save_tarefas",
    "USUARIOS_CSV",
    "TAREFAS_CSV",
]

