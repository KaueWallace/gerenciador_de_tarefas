"""
Funções de gerenciamento de tarefas (CRUD) com persistência em CSV.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from data_manager import load_tarefas, load_usuarios, save_tarefas

STATUS_VALIDOS = ("A Fazer", "Fazendo", "Concluído")


def listar_tarefas() -> List[Dict[str, object]]:
    """
    Retorna todas as tarefas ordenadas pelo identificador.
    """
    tarefas = load_tarefas()
    return sorted(tarefas, key=lambda tarefa: int(tarefa["id"]))


def _proximo_id(tarefas: List[Dict[str, object]]) -> int:
    if not tarefas:
        return 1
    return max(int(tarefa["id"]) for tarefa in tarefas) + 1


def _validar_status(status: str) -> str:
    status = status.strip()
    if status not in STATUS_VALIDOS:
        raise ValueError(f"Status inválido. Utilize um dos valores: {', '.join(STATUS_VALIDOS)}.")
    return status


def _validar_usuario(usuario_id: Optional[int]) -> Optional[int]:
    if usuario_id is None:
        return None

    usuarios = load_usuarios()
    ids_validos = {int(usuario["id"]) for usuario in usuarios}
    if int(usuario_id) not in ids_validos:
        raise ValueError("Usuário responsável inválido.")
    return int(usuario_id)


def adicionar_tarefa(
    titulo: str,
    descricao: str,
    status: str,
    usuario_id: Optional[int],
) -> Dict[str, object]:
    """
    Cria uma nova tarefa e persiste no arquivo CSV.
    """
    titulo = titulo.strip()
    descricao = descricao.strip()
    if not titulo:
        raise ValueError("Título é obrigatório.")

    status = _validar_status(status)
    usuario_id = _validar_usuario(usuario_id)

    tarefas = load_tarefas()
    nova_tarefa = {
        "id": _proximo_id(tarefas),
        "titulo": titulo,
        "descricao": descricao,
        "status": status,
        "usuario_id": usuario_id,
    }
    tarefas.append(nova_tarefa)
    save_tarefas(tarefas)
    return nova_tarefa


def atualizar_tarefa(
    tarefa_id: int,
    titulo: str,
    descricao: str,
    status: str,
    usuario_id: Optional[int],
) -> Optional[Dict[str, object]]:
    """
    Atualiza os dados de uma tarefa.
    """
    titulo = titulo.strip()
    descricao = descricao.strip()
    if not titulo:
        raise ValueError("Título é obrigatório.")

    status = _validar_status(status)
    usuario_id = _validar_usuario(usuario_id)

    tarefas = load_tarefas()
    for tarefa in tarefas:
        if int(tarefa["id"]) == int(tarefa_id):
            tarefa["titulo"] = titulo
            tarefa["descricao"] = descricao
            tarefa["status"] = status
            tarefa["usuario_id"] = usuario_id
            save_tarefas(tarefas)
            return tarefa
    return None


def remover_tarefa(tarefa_id: int) -> bool:
    """
    Remove uma tarefa existente.
    """
    tarefas = load_tarefas()
    nova_lista = [tarefa for tarefa in tarefas if int(tarefa["id"]) != int(tarefa_id)]
    if len(nova_lista) == len(tarefas):
        return False
    save_tarefas(nova_lista)
    return True


__all__ = [
    "listar_tarefas",
    "adicionar_tarefa",
    "atualizar_tarefa",
    "remover_tarefa",
    "STATUS_VALIDOS",
]

