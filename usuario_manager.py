"""
Funções de gerenciamento de usuários (CRUD) utilizando os utilitários
de persistência definidos em ``data_manager``.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from data_manager import load_tarefas, load_usuarios, save_tarefas, save_usuarios


def listar_usuarios() -> List[Dict[str, object]]:
    """
    Retorna a lista de usuários ordenada por nome.
    """
    usuarios = load_usuarios()
    return sorted(usuarios, key=lambda usuario: usuario["nome"].lower())


def _proximo_id(usuarios: List[Dict[str, object]]) -> int:
    """
    Calcula o próximo identificador de usuário.
    """
    if not usuarios:
        return 1
    return max(int(usuario["id"]) for usuario in usuarios) + 1


def adicionar_usuario(nome: str, email: str) -> Dict[str, object]:
    """
    Cadastra um novo usuário e persiste a alteração.
    """
    nome = nome.strip()
    email = email.strip()
    if not nome or not email:
        raise ValueError("Nome e e-mail são obrigatórios.")

    usuarios = load_usuarios()
    novo_usuario = {"id": _proximo_id(usuarios), "nome": nome, "email": email}
    usuarios.append(novo_usuario)
    save_usuarios(usuarios)
    return novo_usuario


def atualizar_usuario(usuario_id: int, nome: str, email: str) -> Optional[Dict[str, object]]:
    """
    Atualiza os dados de um usuário existente.
    """
    nome = nome.strip()
    email = email.strip()
    if not nome or not email:
        raise ValueError("Nome e e-mail são obrigatórios.")

    usuarios = load_usuarios()
    for usuario in usuarios:
        if int(usuario["id"]) == int(usuario_id):
            usuario["nome"] = nome
            usuario["email"] = email
            save_usuarios(usuarios)
            return usuario
    return None


def remover_usuario(usuario_id: int) -> bool:
    """
    Remove um usuário e atualiza as tarefas relacionadas conforme especificação.
    """
    usuarios = load_usuarios()
    usuario_index = None
    usuario_nome = ""

    for idx, usuario in enumerate(usuarios):
        if int(usuario["id"]) == int(usuario_id):
            usuario_index = idx
            usuario_nome = usuario.get("nome", "").strip()
            break

    if usuario_index is None:
        return False

    # Remove o usuário
    usuarios.pop(usuario_index)
    save_usuarios(usuarios)

    # Atualiza as tarefas associadas
    if usuario_nome:
        tarefas = load_tarefas()
        alteracoes = False
        historico_marcador = f"Antigo responsável: {usuario_nome}"

        for tarefa in tarefas:
            if tarefa.get("usuario_id") == int(usuario_id):
                tarefa["usuario_id"] = None
                descricao = tarefa.get("descricao", "").strip()

                # Evita duplicar o histórico
                if historico_marcador not in descricao:
                    if descricao:
                        descricao += "\n"
                    descricao += historico_marcador
                    tarefa["descricao"] = descricao
                alteracoes = True

        if alteracoes:
            save_tarefas(tarefas)

    return True


__all__ = [
    "listar_usuarios",
    "adicionar_usuario",
    "atualizar_usuario",
    "remover_usuario",
]

