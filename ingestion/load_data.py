
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
import random
import duckdb
import os

# Configuração
DEFAULT_DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "educacao.duckdb"
)

DB_PATH = Path(
    os.environ.get("EDUCACAO_DB_PATH", str(DEFAULT_DB_PATH))
)

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

rng = random.Random(42)
loaded_at = datetime.now(timezone.utc)

# Dados sintéticos
professores = [
    (1, "Carlos Silva", "A"),
    (2, "Maria Santos", "A"),
    (3, "Ana Lima", "A"),
    (4, "Pedro Souza", "A"),
    (5, "Juliana Costa", "A"),
    (6, "Rafael Alves", "A"),
]

turmas = [
    (1, "Turma Python", "Python"),
    (2, "Turma SQL", "Banco de Dados"),
    (3, "Turma Estatística", "Estatística"),
    (4, "Turma Engenharia", "Engenharia de Dados"),
]

aulas = []
avaliacoes = []

for aula_id in range(1, 61):

    professor_id = rng.randint(1, 6)
    turma_id = rng.randint(1, 4)
    data_aula = date(2026, 10, 1) + timedelta(
        days=aula_id - 1
    )

    aulas.append((
        aula_id,
        professor_id,
        turma_id,
        data_aula
    ))

    for _ in range(10):

        avaliacao_id = len(avaliacoes) + 1
        concluida = rng.random() < 0.9

        nota = (
            rng.choices(
                [1, 2, 3, 4, 5],
                weights=[2, 3, 10, 35, 50]
            )[0]
            if concluida
            else None
        )

        avaliacoes.append((
            avaliacao_id,
            aula_id,
            nota,
            "C" if concluida else "P",
            data_aula if concluida else None,
            loaded_at
        ))

# Conexão com o DuckDB
con = duckdb.connect(str(DB_PATH))

try:
    con.execute("BEGIN TRANSACTION")

    con.execute("CREATE SCHEMA IF NOT EXISTS raw")

    con.execute("""
        CREATE OR REPLACE TABLE raw.professores (
            id INTEGER,
            nome VARCHAR,
            status VARCHAR
        )
    """)

    con.execute("""
        CREATE OR REPLACE TABLE raw.turmas (
            id INTEGER,
            nome VARCHAR,
            curso VARCHAR
        )
    """)

    con.execute("""
        CREATE OR REPLACE TABLE raw.aulas (
            id INTEGER,
            professor_id INTEGER,
            turma_id INTEGER,
            data_aula DATE
        )
    """)

    con.execute("""
        CREATE OR REPLACE TABLE raw.avaliacoes (
            id INTEGER,
            aula_id INTEGER,
            nota INTEGER,
            status VARCHAR,
            data_resposta DATE,
            loaded_at TIMESTAMPTZ
        )
    """)

    con.executemany(
        "INSERT INTO raw.professores VALUES (?, ?, ?)",
        professores
    )

    con.executemany(
        "INSERT INTO raw.turmas VALUES (?, ?, ?)",
        turmas
    )

    con.executemany(
        "INSERT INTO raw.aulas VALUES (?, ?, ?, ?)",
        aulas
    )

    con.executemany(
        "INSERT INTO raw.avaliacoes VALUES (?, ?, ?, ?, ?, ?)",
        avaliacoes
    )

    con.execute("COMMIT")

except Exception:
    con.execute("ROLLBACK")
    raise

finally:
    con.close()

print("Ingestão concluída com sucesso!")
print(f"Professores: {len(professores)}")
print(f"Turmas: {len(turmas)}")
print(f"Aulas: {len(aulas)}")
print(f"Avaliações: {len(avaliacoes)}")
