"""
Indicadores calculados a partir
da base de decisões.

A V1 fica simples de propósito:
nada de econometria ainda.
"""


import pandas as pd


def calcular_total_registros(
    dados: pd.DataFrame,
) -> int:

    return len(
        dados
    )


def calcular_total_desistencias(
    dados: pd.DataFrame,
) -> int:

    if dados.empty:
        return 0

    return int(
        (
            dados["decisao"]
            == "Desisti"
        ).sum()
    )


def calcular_total_substituicoes(
    dados: pd.DataFrame,
) -> int:

    if dados.empty:
        return 0

    return int(
        (
            dados["decisao"]
            == "Troquei"
        ).sum()
    )


def calcular_taxa_decisao(
    dados: pd.DataFrame,
    decisao: str,
) -> float:
    """Calcula a participação percentual de uma decisão."""
    total = len(dados)
    if total == 0:
        return 0.0

    quantidade = int((dados["decisao"] == decisao).sum())
    return quantidade / total * 100


def calcular_taxa_compra(dados: pd.DataFrame) -> float:
    return calcular_taxa_decisao(dados, "Comprei")


def calcular_taxa_substituicao(dados: pd.DataFrame) -> float:
    return calcular_taxa_decisao(dados, "Troquei")


def calcular_taxa_desistencia(dados: pd.DataFrame) -> float:
    return calcular_taxa_decisao(dados, "Desisti")


def calcular_taxa_espera(dados: pd.DataFrame) -> float:
    return calcular_taxa_decisao(dados, "Esperei")


def calcular_diferenca_desembolso_substituicoes(
    dados: pd.DataFrame,
) -> float:

    """
    Soma a diferença de desembolso nas trocas.

    Valores positivos indicam menor desembolso com o
    substituto; valores negativos indicam maior desembolso.
    """

    if dados.empty:
        return 0.0

    trocas = dados[
        dados["decisao"]
        == "Troquei"
    ].copy()

    trocas = trocas.dropna(
        subset=[
            "preco_observado",
            "preco_substituto",
        ]
    )

    if trocas.empty:
        return 0.0

    diferenca_desembolso = (
        trocas["preco_observado"]
        - trocas["preco_substituto"]
    )

    return float(
        diferenca_desembolso.sum()
    )


def diferenca_preco_esperado(
    dados: pd.DataFrame,
) -> float | None:

    """
    Diferença média em reais
    entre preço observado e esperado.
    """

    if dados.empty:
        return None

    validos = dados.dropna(
        subset=[
            "preco_esperado",
            "preco_observado",
        ]
    )

    if validos.empty:
        return None

    diferencas = (
        validos["preco_observado"]
        - validos["preco_esperado"]
    )

    return float(
        diferencas.mean()
    )


def tabela_percepcao_precos(
    dados: pd.DataFrame,
) -> pd.DataFrame:

    """
    Cria uma tabela com a diferença
    percentual entre preço esperado
    e preço observado.
    """

    validos = dados.dropna(
        subset=[
            "preco_esperado",
            "preco_observado",
        ]
    ).copy()

    if validos.empty:
        return validos

    # Evita divisão por zero.
    validos = validos[
        validos["preco_esperado"]
        > 0
    ].copy()

    if validos.empty:
        return validos

    validos[
        "diferenca_pct"
    ] = (
        (
            validos["preco_observado"]
            - validos["preco_esperado"]
        )
        / validos["preco_esperado"]
        * 100
    )

    return validos[
        [
            "produto",
            "preco_esperado",
            "preco_observado",
            "diferenca_pct",
        ]
    ].sort_values(
        "diferenca_pct",
        ascending=False,
    )


def tabela_substituicoes(
    dados: pd.DataFrame,
) -> pd.DataFrame:

    """
    Cria uma tabela com a diferença de desembolso
    em cada substituição.
    """

    trocas = dados[
        dados["decisao"]
        == "Troquei"
    ].dropna(
        subset=[
            "preco_substituto"
        ]
    ).copy()

    if trocas.empty:
        return trocas

    trocas[
        "diferenca_desembolso"
    ] = (
        trocas["preco_observado"]
        - trocas["preco_substituto"]
    )

    return trocas[
        [
            "produto",
            "preco_observado",
            "produto_substituto",
            "preco_substituto",
            "diferenca_desembolso",
        ]
    ]


def tabela_decisoes_por_categoria(
    dados: pd.DataFrame,
) -> pd.DataFrame:
    """Conta as decisões registradas em cada categoria."""
    if dados.empty:
        return pd.DataFrame()

    return pd.crosstab(
        dados["categoria"],
        dados["decisao"],
    )
