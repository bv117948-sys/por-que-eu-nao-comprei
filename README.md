# 🛒 Por que eu não comprei?

Diário de decisões de consumo.

Toda vez que você compra, troca, desiste ou espera para comprar algo, o aplicativo registra essa decisão — incluindo preço, motivo, categoria e, quando houver, o produto escolhido como substituto.

Com o tempo, os dados gerados pelo próprio uso do aplicativo formam uma base para analisar padrões de consumo.

## Por que esse projeto existe?

A maioria dos aplicativos financeiros registra principalmente aquilo que foi comprado.

Este projeto também registra aquilo que quase foi comprado, mas acabou sendo substituído, adiado ou abandonado.

O dado principal não é apenas o preço.

É a decisão.

## Funcionalidades

A V1 permite:

- registrar uma decisão de consumo;
- registrar preço observado;
- registrar preço esperado opcionalmente;
- classificar a decisão como compra, troca, desistência ou espera;
- registrar o principal motivo da decisão;
- registrar produtos substitutos;
- registrar o preço do substituto;
- adicionar quantidade e observações;
- visualizar métricas em um dashboard;
- comparar preço esperado e observado;
- calcular a diferença de desembolso em substituições;
- consultar o histórico completo;
- excluir registros.

## Stack

- Python 3.10+
- Streamlit
- SQLite
- Pandas
- Git
- GitHub

## Estrutura

```text
por-que-eu-nao-comprei/
├── app.py
├── database.py
├── analytics.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
└── data/
    └── decisoes.db
```

O arquivo `decisoes.db` é criado automaticamente durante o uso e não deve ser enviado ao GitHub.

## Instalação

Instale as dependências:

```bash
pip install -r requirements.txt
```

Depois execute:

```bash
streamlit run app.py
```

O Streamlit abrirá o aplicativo no navegador.

## Modelo de dados

| Campo | Uso |
|---|---|
| `id` | identificador do registro |
| `produto` | produto observado |
| `categoria` | categoria de consumo |
| `preco_observado` | preço encontrado |
| `preco_esperado` | preço que o usuário esperava encontrar |
| `decisao` | comprei / troquei / desisti / esperei |
| `motivo` | principal motivo da decisão |
| `produto_substituto` | produto escolhido no lugar |
| `preco_substituto` | preço do substituto |
| `quantidade` | tamanho ou quantidade |
| `observacao` | contexto adicional |
| `data` | data da decisão |

## Possibilidades de análise

Com o crescimento da base será possível investigar, por exemplo:

- em quais categorias há mais desistências;
- quais motivos aparecem com mais frequência;
- diferença entre preço esperado e observado;
- diferença de desembolso acumulada por substituições;
- produtos mais frequentemente substituídos;
- evolução da percepção de preços;
- mudanças de decisão ao longo do tempo.

## Roadmap

- **V1** — registro manual + SQLite + dashboard básico
- **V2** — filtros por período e categoria + edição de registros
- **V3** — evolução do preço esperado × observado
- **V4** — histórico por produto e análise de substituições
- **V5** — análise econômica mais profunda com a base gerada pelo próprio aplicativo

## Privacidade

Os dados reais de consumo ficam armazenados localmente em:

```text
data/decisoes.db
```

Esse arquivo está incluído no `.gitignore`.

Dados pessoais reais não devem ser enviados ao repositório público.

## Objetivo

O projeto combina desenvolvimento de software e análise de dados para criar uma base própria sobre decisões de consumo.

A proposta é permitir que o aplicativo evolua junto com a base de dados e, futuramente, possibilite análises econômicas mais aprofundadas.
