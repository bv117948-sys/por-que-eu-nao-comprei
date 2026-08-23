"""
Camada de acesso ao banco de dados SQLite
do projeto "Por que eu não comprei?".

O banco fica em data/decisoes.db.

Com o uso real, esse banco passa a conter
dados pessoais de consumo, por isso ele não
deve ser enviado ao GitHub.
"""


from pathlib import Path
import sqlite3

import pandas as pd

from config import CATEGORIAS, DECISOES, MOTIVOS


PASTA_PROJETO = Path(__file__).resolve().parent
PASTA_DADOS = PASTA_PROJETO / "data"
BANCO_DADOS = PASTA_DADOS / "decisoes.db"


def conectar() -> sqlite3.Connection:
    """
    Garante que a pasta data exista
    e abre a conexão com o banco.
    """

    PASTA_DADOS.mkdir(
        exist_ok=True
    )

    return sqlite3.connect(
        BANCO_DADOS
    )


def criar_banco() -> None:
    """
    Cria a tabela decisoes
    caso ela ainda não exista.
    """

    with conectar() as conexao:

        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS decisoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                produto TEXT NOT NULL,
                categoria TEXT NOT NULL,
                preco_observado REAL NOT NULL,
                preco_esperado REAL,
                decisao TEXT NOT NULL,
                motivo TEXT NOT NULL,
                produto_substituto TEXT,
                preco_substituto REAL,
                quantidade TEXT,
                observacao TEXT,
                data TEXT NOT NULL
            )
            """
        )

        conexao.commit()


def adicionar_decisao(
    produto: str,
    categoria: str,
    preco_observado: float,
    preco_esperado: float | None,
    decisao: str,
    motivo: str,
    produto_substituto: str | None,
    preco_substituto: float | None,
    quantidade: str | None,
    observacao: str | None,
    data: str,
) -> None:
    """
    Insere uma nova decisão de compra
    no banco de dados.
    """

    produto = produto.strip()

    if not produto:
        raise ValueError("O produto não pode estar vazio.")
    if preco_observado <= 0:
        raise ValueError("O preço observado deve ser maior que zero.")
    if preco_esperado is not None and preco_esperado <= 0:
        raise ValueError("O preço esperado deve ser maior que zero.")
    if categoria not in CATEGORIAS:
        raise ValueError("Categoria inválida.")
    if decisao not in DECISOES:
        raise ValueError("Decisão inválida.")
    if motivo not in MOTIVOS:
        raise ValueError("Motivo inválido.")

    if decisao == "Troquei":
        produto_substituto = (
            produto_substituto.strip()
            if produto_substituto
            else None
        )
        if not produto_substituto:
            raise ValueError("O produto substituto deve ser informado.")
        if preco_substituto is None or preco_substituto <= 0:
            raise ValueError("O preço do substituto deve ser maior que zero.")
    else:
        produto_substituto = None
        preco_substituto = None

    with conectar() as conexao:

        conexao.execute(
            """
            INSERT INTO decisoes (
                produto,
                categoria,
                preco_observado,
                preco_esperado,
                decisao,
                motivo,
                produto_substituto,
                preco_substituto,
                quantidade,
                observacao,
                data
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                produto,
                categoria,
                preco_observado,
                preco_esperado,
                decisao,
                motivo,
                produto_substituto,
                preco_substituto,
                quantidade,
                observacao,
                data,
            ),
        )

        conexao.commit()


def excluir_decisao(
    decisao_id: int,
) -> bool:
    """
    Remove um registro pelo id.
    """

    with conectar() as conexao:

        cursor = conexao.execute(
            """
            DELETE FROM decisoes
            WHERE id = ?
            """,
            (
                decisao_id,
            ),
        )

        conexao.commit()
        return cursor.rowcount > 0


def carregar_decisoes() -> pd.DataFrame:
    """
    Carrega todas as decisões
    em um DataFrame.

    As mais recentes aparecem primeiro.
    """

    with conectar() as conexao:
        try:
            return pd.read_sql_query(
                """
                SELECT *
                FROM decisoes
                ORDER BY data DESC, id DESC
                """,
                conexao,
            )
        except pd.errors.DatabaseError as erro:
            raise sqlite3.DatabaseError(
                "Não foi possível consultar as decisões."
            ) from erro
