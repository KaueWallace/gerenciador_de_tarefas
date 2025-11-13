from __future__ import annotations

import streamlit as st

from tarefa_manager import (
    STATUS_VALIDOS,
    adicionar_tarefa,
    atualizar_tarefa,
    listar_tarefas,
    remover_tarefa,
)
from usuario_manager import (
    adicionar_usuario,
    atualizar_usuario,
    listar_usuarios,
    remover_usuario,
)


st.set_page_config(
    page_title="Gerenciador de Tarefas da Equipe",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _usuarios_map() -> dict[int, str]:
    return {int(usuario["id"]): usuario["nome"] for usuario in listar_usuarios()}


def _descricao_curta(descricao: str, limite: int = 140) -> str:
    descricao = (descricao or "").strip()
    if not descricao:
        return "Sem descrição."

    primeira_linha = descricao.splitlines()[0]
    if len(primeira_linha) <= limite:
        return primeira_linha
    return primeira_linha[: limite - 3] + "..."


def _extrair_historico(descricao: str) -> str | None:
    linhas = [linha.strip() for linha in (descricao or "").splitlines()]
    for linha in reversed(linhas):
        if linha.lower().startswith("antigo responsável:"):
            return linha
    return None


def _form_tarefa(nova: bool, tarefa: dict | None = None) -> None:
    usuarios = listar_usuarios()
    usuarios_opcoes = {"Sem responsável": None}
    usuarios_opcoes.update({usuario["nome"]: int(usuario["id"]) for usuario in usuarios})

    titulo_padrao = tarefa["titulo"] if tarefa else ""
    descricao_padrao = tarefa["descricao"] if tarefa else ""
    status_padrao = tarefa["status"] if tarefa else STATUS_VALIDOS[0]
    usuario_padrao = tarefa.get("usuario_id") if tarefa else None

    titulo_form = "Cadastrar nova tarefa" if nova else "Editar tarefa"
    expandido = nova or bool(st.session_state.get("tarefa_em_edicao"))

    with st.expander(titulo_form, expanded=expandido):
        form_key = "form_nova_tarefa" if nova else f"form_editar_{tarefa['id']}"
        with st.form(key=form_key, clear_on_submit=nova):
            titulo = st.text_input("Título", value=titulo_padrao)
            descricao = st.text_area("Descrição", value=descricao_padrao, height=150)
            status = st.selectbox("Status", STATUS_VALIDOS, index=STATUS_VALIDOS.index(status_padrao))
            responsavel = st.selectbox(
                "Responsável",
                options=list(usuarios_opcoes.keys()),
                index=list(usuarios_opcoes.values()).index(usuario_padrao),
            )

            submitted = st.form_submit_button("Salvar")
            if submitted:
                try:
                    usuario_id = usuarios_opcoes[responsavel]
                    if nova:
                        adicionar_tarefa(titulo, descricao, status, usuario_id)
                        st.success("Tarefa cadastrada com sucesso!")
                    else:
                        atualizar_tarefa(
                            tarefa["id"],
                            titulo,
                            descricao,
                            status,
                            usuario_id,
                        )
                        st.success("Tarefa atualizada com sucesso!")
                        st.session_state.pop("tarefa_em_edicao", None)
                    st.experimental_rerun()
                except ValueError as erro:
                    st.error(str(erro))


def pagina_dashboard() -> None:
    st.header("Dashboard de Tarefas")

    if st.session_state.get("tarefa_em_edicao"):
        tarefa_id = st.session_state["tarefa_em_edicao"]
        tarefas = listar_tarefas()
        tarefa = next((item for item in tarefas if int(item["id"]) == int(tarefa_id)), None)
        if tarefa:
            _form_tarefa(False, tarefa)
        else:
            st.session_state.pop("tarefa_em_edicao", None)

    _form_tarefa(True)

    usuarios_map = _usuarios_map()
    tarefas = listar_tarefas()

    col_a_fazer, col_fazendo, col_concluido = st.columns(3)
    colunas = {"A Fazer": col_a_fazer, "Fazendo": col_fazendo, "Concluído": col_concluido}

    for status in STATUS_VALIDOS:
        with colunas[status]:
            st.subheader(status)

    for tarefa in tarefas:
        coluna = colunas.get(tarefa["status"], colunas["A Fazer"])
        responsavel = usuarios_map.get(tarefa.get("usuario_id"))
        historico = _extrair_historico(tarefa.get("descricao", ""))

        with coluna:
            with st.container(border=True):
                st.markdown(f"**{tarefa['titulo']}**")
                st.caption(_descricao_curta(tarefa.get("descricao", "")))
                st.caption(f"Responsável: {responsavel or 'Sem responsável'}")
                if historico and responsavel is None:
                    st.write(f"_{historico}_")

                botao_editar, botao_excluir = st.columns(2)
                with botao_editar:
                    if st.button("Editar", key=f"editar_{tarefa['id']}"):
                        st.session_state["tarefa_em_edicao"] = tarefa["id"]
                        st.experimental_rerun()
                with botao_excluir:
                    if st.button("Excluir", key=f"excluir_{tarefa['id']}"):
                        remover_tarefa(tarefa["id"])
                        st.success("Tarefa removida com sucesso!")
                        st.experimental_rerun()


def _form_usuario(novo: bool, usuario: dict | None = None) -> None:
    titulo = "Cadastrar novo usuário" if novo else f"Editar usuário #{usuario['id']}"
    form_key = "form_novo_usuario" if novo else f"form_editar_usuario_{usuario['id']}"

    with st.expander(titulo, expanded=novo or bool(usuario)):
        with st.form(key=form_key, clear_on_submit=novo):
            nome = st.text_input("Nome", value=usuario["nome"] if usuario else "")
            email = st.text_input("E-mail", value=usuario["email"] if usuario else "")

            submitted = st.form_submit_button("Salvar")
            if submitted:
                try:
                    if novo:
                        adicionar_usuario(nome, email)
                        st.success("Usuário cadastrado com sucesso!")
                    else:
                        atualizar_usuario(usuario["id"], nome, email)
                        st.success("Usuário atualizado com sucesso!")
                        st.session_state.pop("usuario_em_edicao", None)
                    st.experimental_rerun()
                except ValueError as erro:
                    st.error(str(erro))


def pagina_usuarios() -> None:
    st.header("Gerenciamento de Usuários")

    usuario_editando_id = st.session_state.get("usuario_em_edicao")
    if usuario_editando_id is not None:
        usuarios = listar_usuarios()
        usuario_selecionado = next(
            (usuario for usuario in usuarios if int(usuario["id"]) == int(usuario_editando_id)),
            None,
        )
        if usuario_selecionado:
            _form_usuario(False, usuario_selecionado)
        else:
            st.session_state.pop("usuario_em_edicao", None)

    _form_usuario(True)

    usuarios = listar_usuarios()
    if not usuarios:
        st.info("Nenhum usuário cadastrado até o momento.")
        return

    for usuario in usuarios:
        with st.container(border=True):
            st.markdown(f"**{usuario['nome']}**")
            st.caption(usuario["email"])
            col_editar, col_excluir = st.columns(2)
            with col_editar:
                if st.button("Editar", key=f"editar_usuario_{usuario['id']}"):
                    st.session_state["usuario_em_edicao"] = usuario["id"]
                    st.experimental_rerun()
            with col_excluir:
                if st.button("Excluir", key=f"excluir_usuario_{usuario['id']}"):
                    removido = remover_usuario(usuario["id"])
                    if removido:
                        st.success("Usuário removido com sucesso!")
                    else:
                        st.error("Não foi possível remover o usuário.")
                    st.experimental_rerun()


def main() -> None:
    st.sidebar.title("Navegação")
    pagina = st.sidebar.radio(
        "Escolha uma opção",
        options=("Dashboard de Tarefas", "Gerenciamento de Usuários"),
        key="pagina_atual",
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("Gerencie usuários e tarefas de forma simples e rápida.")

    if pagina == "Dashboard de Tarefas":
        pagina_dashboard()
    else:
        pagina_usuarios()


if __name__ == "__main__":
    main()

