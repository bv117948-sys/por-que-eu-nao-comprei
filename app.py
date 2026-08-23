"""
"Por que eu não comprei?"

Diário de decisões de consumo.

V1:
- registrar decisões;
- acompanhar métricas;
- visualizar histórico;
- gerar uma base própria para análises futuras.
"""


from datetime import date
import sqlite3

import pandas as pd
import streamlit as st

from analytics import (
    calcular_diferenca_desembolso_substituicoes,
    calcular_total_desistencias,
    calcular_total_registros,
    calcular_total_substituicoes,
    diferenca_preco_esperado,
    tabela_percepcao_precos,
    tabela_substituicoes,
)

from config import (
    CATEGORIAS,
    DECISOES,
    MOTIVOS,
)

from database import (
    adicionar_decisao,
    carregar_decisoes,
    criar_banco,
    excluir_decisao,
)


# ============================================================
# PAGINA
# ============================================================

st.set_page_config(
    page_title="Por que eu não comprei?",
    page_icon="🛒",
    layout="wide",
)


def formatar_moeda(valor: float | None) -> str:
    """Formata um valor monetário no padrão brasileiro."""
    if pd.isna(valor):
        return "—"

    formatado = f"{valor:,.2f}"
    return f"R$ {formatado.replace(',', 'X').replace('.', ',').replace('X', '.')}"


try:
    criar_banco()
except sqlite3.Error:
    st.error("Não foi possível acessar o banco de dados. Verifique o arquivo e tente novamente.")
    st.stop()


st.title(
    "Por que eu não comprei?"
)

st.write(
    "Registre decisões de compra e acompanhe "
    "como preços influenciam suas escolhas."
)


aba_registro, aba_dashboard, aba_historico = (
    st.tabs(
        [
            "Registrar decisão",
            "Dashboard",
            "Histórico",
        ]
    )
)


# ============================================================
# REGISTRO
# ============================================================

with aba_registro:

    st.subheader(
        "Nova decisão"
    )

    produto = st.text_input(
        "Produto"
    )

    categoria = st.selectbox(
        "Categoria",
        CATEGORIAS,
    )

    preco_observado = st.number_input(
        "Preço observado",
        min_value=0.0,
        step=0.50,
        format="%.2f",
    )


    informou_esperado = st.checkbox(
        "Quero registrar o preço que eu esperava"
    )


    preco_esperado = None

    if informou_esperado:

        preco_esperado = st.number_input(
            "Preço esperado",
            min_value=0.01,
            step=0.50,
            format="%.2f",
        )


    decisao = st.selectbox(
        "O que você fez?",
        DECISOES,
    )


    motivo = st.selectbox(
        "Principal motivo",
        MOTIVOS,
    )


    produto_substituto = None

    preco_substituto = None


    if decisao == "Troquei":

        produto_substituto = (
            st.text_input(
                "Produto escolhido no lugar"
            )
        )

        preco_substituto = (
            st.number_input(
                "Preço do produto substituto",
                min_value=0.0,
                step=0.50,
                format="%.2f",
            )
        )


    quantidade = st.text_input(
        "Quantidade ou tamanho da embalagem",
        placeholder=(
            "Ex.: 500 g, 1 L, "
            "12 unidades"
        ),
    )


    observacao = st.text_area(
        "Observação"
    )


    data_registro = st.date_input(
        "Data",
        value=date.today(),
    )


    salvar = st.button(
        "Salvar decisão",
        type="primary",
    )


    if salvar:

        if not produto.strip():

            st.error(
                "Informe o produto."
            )

        elif preco_observado <= 0:

            st.error(
                "Informe um preço observado válido."
            )

        elif (
            decisao == "Troquei"
            and (
                not produto_substituto
                or not produto_substituto.strip()
            )
        ):

            st.error(
                "Informe o produto substituto."
            )

        elif (
            decisao == "Troquei"
            and (
                preco_substituto is None
                or preco_substituto <= 0
            )
        ):

            st.error(
                "Informe o preço do produto substituto."
            )

        else:

            try:
                adicionar_decisao(
                    produto=produto.strip(),
                    categoria=categoria,
                    preco_observado=preco_observado,
                    preco_esperado=preco_esperado,
                    decisao=decisao,
                    motivo=motivo,
                    produto_substituto=(
                        produto_substituto.strip()
                        if produto_substituto
                        else None
                    ),
                    preco_substituto=preco_substituto,
                    quantidade=quantidade.strip() or None,
                    observacao=observacao.strip() or None,
                    data=data_registro.isoformat(),
                )
            except ValueError as erro:
                st.error(str(erro))
            except sqlite3.Error:
                st.error("Não foi possível salvar a decisão. Tente novamente.")
            else:
                st.success("Decisão registrada.")


# ============================================================
# DASHBOARD
# ============================================================

with aba_dashboard:

    st.subheader(
        "Resumo das decisões"
    )

    try:
        dados = carregar_decisoes()
    except sqlite3.Error:
        st.error("Não foi possível carregar os dados do dashboard.")
        dados = None


    if dados is None:
        pass

    elif dados.empty:

        st.info(
            "Nenhuma decisão registrada ainda."
        )

    else:

        total = calcular_total_registros(
            dados
        )

        desistencias = (
            calcular_total_desistencias(
                dados
            )
        )

        substituicoes = (
            calcular_total_substituicoes(
                dados
            )
        )

        diferenca_desembolso = (
            calcular_diferenca_desembolso_substituicoes(
                dados
            )
        )


        col1, col2, col3, col4 = (
            st.columns(
                4
            )
        )


        col1.metric(
            "Registros",
            total,
        )

        col2.metric(
            "Desistências",
            desistencias,
        )

        col3.metric(
            "Substituições",
            substituicoes,
        )

        col4.metric(
            "Diferença de desembolso",
            formatar_moeda(diferenca_desembolso),
            help=(
                "Valor positivo: o substituto exigiu menor desembolso. "
                "Valor negativo: o substituto exigiu maior desembolso."
            ),
        )


        diferenca = (
            diferenca_preco_esperado(
                dados
            )
        )


        if diferenca is not None:

            st.metric(
                (
                    "Diferença média entre "
                    "preço observado e esperado"
                ),
                formatar_moeda(diferenca),
            )


        st.divider()


        col_a, col_b = st.columns(
            2
        )


        with col_a:

            st.subheader(
                "Decisões"
            )

            st.bar_chart(
                dados[
                    "decisao"
                ].value_counts()
            )


        with col_b:

            st.subheader(
                "Motivos"
            )

            st.bar_chart(
                dados[
                    "motivo"
                ].value_counts()
            )


        st.divider()


        st.subheader(
            "Percepção de preço"
        )


        percepcao = (
            tabela_percepcao_precos(
                dados
            )
        )


        if percepcao.empty:

            st.caption(
                "Preencha o preço esperado "
                "em alguns registros para "
                "ver essa análise."
            )

        else:

            percepcao_exibicao = percepcao.copy()
            for coluna in ["preco_esperado", "preco_observado"]:
                percepcao_exibicao[coluna] = percepcao_exibicao[coluna].map(formatar_moeda)

            st.dataframe(
                percepcao_exibicao.rename(
                    columns={
                        "diferenca_pct":
                            "diferença (%)"
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )


        st.subheader(
            "Substituições e diferença de desembolso"
        )


        trocas = tabela_substituicoes(
            dados
        )


        if trocas.empty:

            st.caption(
                "Registre trocas com preço "
                "do substituto para ver "
                "essa análise."
            )

        else:

            trocas_exibicao = trocas.copy()
            for coluna in [
                "preco_observado",
                "preco_substituto",
                "diferenca_desembolso",
            ]:
                trocas_exibicao[coluna] = trocas_exibicao[coluna].map(formatar_moeda)

            st.dataframe(
                trocas_exibicao.rename(
                    columns={
                        "diferenca_desembolso": "diferença de desembolso"
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )

            st.caption(
                "Valores positivos indicam menor desembolso com o substituto; "
                "valores negativos indicam maior desembolso."
            )


# ============================================================
# HISTORICO
# ============================================================

with aba_historico:

    st.subheader(
        "Histórico completo"
    )

    try:
        dados = carregar_decisoes()
    except sqlite3.Error:
        st.error("Não foi possível carregar o histórico.")
        dados = None


    if dados is None:
        pass

    elif dados.empty:

        st.info(
            "Nenhum registro ainda."
        )

    else:

        historico_exibicao = dados.copy()
        for coluna in ["preco_observado", "preco_esperado", "preco_substituto"]:
            historico_exibicao[coluna] = historico_exibicao[coluna].map(formatar_moeda)

        st.dataframe(
            historico_exibicao,
            use_container_width=True,
            hide_index=True,
        )


        st.divider()


        st.subheader(
            "Excluir registro"
        )


        opcoes_exclusao = {
            int(linha.id): f"{int(linha.id)} — {linha.produto} — {linha.data}"
            for linha in dados.itertuples()
        }


        id_excluir = st.selectbox(
            "Selecione o registro",
            list(opcoes_exclusao),
            format_func=opcoes_exclusao.get,
        )


        confirmar = st.checkbox(
            "Confirmo que quero excluir este registro"
        )


        if st.button(
            "Excluir registro",
            type="secondary",
        ):

            if not confirmar:

                st.warning(
                    "Marque a confirmação antes de excluir."
                )

            else:

                try:
                    excluiu = excluir_decisao(int(id_excluir))
                except sqlite3.Error:
                    st.error("Não foi possível excluir o registro. Tente novamente.")
                else:
                    if excluiu:
                        st.success("Registro excluído.")
                        st.rerun()
                    else:
                        st.warning("O registro selecionado não existe mais.")
