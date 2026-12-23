from pathlib import Path
from fastapi import FastAPI
import duckdb
from fastapi.staticfiles import StaticFiles
import os

app = FastAPI(
    title="Educação Analytics API",
    description="API de indicadores educacionais",
    version="1.0.0"
)

DEFAULT_DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "educacao.duckdb"
)

DB_PATH = Path(
    os.environ.get("EDUCACAO_DB_PATH", str(DEFAULT_DB_PATH))
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "educacao_analytics"
    }


@app.get("/api/indicadores")
def indicadores():

    with duckdb.connect(str(DB_PATH), read_only=True) as con:

        resultado = con.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(resposta_valida), 0),
                COALESCE(SUM(resposta_positiva), 0),
                ROUND(
                    100.0 * SUM(resposta_positiva)
                    / NULLIF(SUM(resposta_valida), 0),
                    2
                )
            FROM main_gold.fct_avaliacoes
        """).fetchall()[0]

    return {
        "total_avaliacoes": resultado[0],
        "respostas_validas": resultado[1],
        "respostas_positivas": resultado[2],
        "csat": resultado[3]
    }

@app.get("/api/professores")
def professores():

    with duckdb.connect(str(DB_PATH), read_only=True) as con:

        resultados = con.execute("""
            SELECT
                d.professor_id,
                d.nome_professor,
                d.ativo,
                COALESCE(SUM(a.total_respostas), 0) AS validas,
                COALESCE(SUM(a.respostas_positivas), 0) AS positivas,
                ROUND(
                    100.0 * SUM(a.respostas_positivas)
                    / NULLIF(SUM(a.total_respostas), 0),
                    2
                ) AS csat
            FROM main_gold.dim_professores d

            LEFT JOIN main_gold.agg_distribuicao_notas a
                ON d.professor_id = a.professor_id

            GROUP BY
                d.professor_id,
                d.nome_professor,
                d.ativo

            ORDER BY csat DESC NULLS LAST, d.professor_id
        """).fetchall()

    return [
        {
            "professor_id": r[0],
            "nome_professor": r[1],
            "ativo": r[2],
            "respostas_validas": r[3],
            "respostas_positivas": r[4],
            "csat": r[5]
        }
        for r in resultados
    ]

@app.get("/api/turmas")
def turmas():

    with duckdb.connect(str(DB_PATH), read_only=True) as con:

        resultados = con.execute("""
            SELECT
                d.turma_id,
                d.nome_turma,
                d.nome_curso,
                COALESCE(SUM(a.total_respostas), 0) AS validas,
                COALESCE(SUM(a.respostas_positivas), 0) AS positivas,
                ROUND(
                    100.0 * SUM(a.respostas_positivas)
                    / NULLIF(SUM(a.total_respostas), 0),
                    2
                ) AS csat
            FROM main_gold.dim_turmas d

            LEFT JOIN main_gold.agg_distribuicao_notas a
                ON d.turma_id = a.turma_id

            GROUP BY
                d.turma_id,
                d.nome_turma,
                d.nome_curso

            ORDER BY csat DESC NULLS LAST, d.turma_id
        """).fetchall()

    return [
        {
            "turma_id": r[0],
            "nome_turma": r[1],
            "nome_curso": r[2],
            "respostas_validas": r[3],
            "respostas_positivas": r[4],
            "csat": r[5]
        }
        for r in resultados
    ]

@app.get("/api/evolucao")
def evolucao():

    with duckdb.connect(str(DB_PATH), read_only=True) as con:

        resultados = con.execute("""
            SELECT
                mes_aula,
                SUM(total_respostas) AS validas,
                SUM(respostas_positivas) AS positivas,
                ROUND(
                    100.0 * SUM(respostas_positivas)
                    / NULLIF(SUM(total_respostas), 0),
                    2
                ) AS csat
            FROM main_gold.agg_distribuicao_notas

            GROUP BY mes_aula
            ORDER BY mes_aula
        """).fetchall()

    return [
        {
            "mes": r[0].isoformat() if r[0] else None,
            "respostas_validas": r[1],
            "respostas_positivas": r[2],
            "csat": r[3]
        }
        for r in resultados
    ]

@app.get("/api/distribuicao")
def distribuicao():

    with duckdb.connect(str(DB_PATH), read_only=True) as con:

        resultado = con.execute("""
            SELECT
                COALESCE(SUM(qtd_nota_1), 0),
                COALESCE(SUM(qtd_nota_2), 0),
                COALESCE(SUM(qtd_nota_3), 0),
                COALESCE(SUM(qtd_nota_4), 0),
                COALESCE(SUM(qtd_nota_5), 0)
            FROM main_gold.agg_distribuicao_notas
        """).fetchall()[0]

    total = sum(resultado)

    return [
        {
            "nota": nota,
            "quantidade": quantidade,
            "percentual": round(
                100 * quantidade / total, 2
            ) if total else None
        }
        for nota, quantidade in enumerate(resultado, start=1)
    ]

FRONTEND_PATH = (
    Path(__file__).resolve().parents[1]
    / "frontend"
)

app.mount(
    "/dashboard",
    StaticFiles(directory=str(FRONTEND_PATH), html=True),
    name="dashboard"
)