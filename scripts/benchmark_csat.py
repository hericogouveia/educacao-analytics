"""Reproducible CSAT benchmark using synthetic data and an isolated DuckDB."""
import argparse
import json
import platform
from statistics import median
from time import perf_counter

import duckdb


def benchmark(valid_rows: int, repetitions: int, threads: int) -> dict:
    # No production database or credentials are used.
    with duckdb.connect(":memory:") as con:
        con.execute(f"SET threads = {threads}")
        total_rows = valid_rows + valid_rows // 10
        con.execute("""
            CREATE TABLE fct_avaliacoes AS
            SELECT
                i AS avaliacao_id,
                1 + CAST(hash(i, 11) % 100 AS INTEGER) AS professor_id,
                1 + CAST(hash(i, 23) % 40 AS INTEGER) AS turma_id,
                DATE '2026-01-01' + CAST(hash(i, 37) % 365 AS INTEGER) AS data_aula,
                CASE WHEN i < ? THEN 1 + CAST(hash(i, 53) % 5 AS INTEGER)
                     ELSE NULL END AS nota,
                CASE WHEN i < ? THEN 1 ELSE 0 END AS resposta_valida,
                CASE WHEN i < ? AND hash(i, 53) % 5 >= 3 THEN 1 ELSE 0 END
                    AS resposta_positiva
            FROM range(?) AS t(i)
        """, [valid_rows, valid_rows, valid_rows, total_rows])
        # Mirrors the grouping, validity filter and counts of the dbt mart
        # agg_distribuicao_notas (with all five rating buckets).
        started = perf_counter()
        con.execute("""
            CREATE TABLE agg_distribuicao_notas AS
            SELECT professor_id, turma_id,
                   CAST(date_trunc('month', data_aula) AS DATE) AS mes_aula,
                   COUNT(*) FILTER (WHERE nota = 1) AS qtd_nota_1,
                   COUNT(*) FILTER (WHERE nota = 2) AS qtd_nota_2,
                   COUNT(*) FILTER (WHERE nota = 3) AS qtd_nota_3,
                   COUNT(*) FILTER (WHERE nota = 4) AS qtd_nota_4,
                   COUNT(*) FILTER (WHERE nota = 5) AS qtd_nota_5,
                   COUNT(*) AS total_respostas,
                   SUM(resposta_positiva) AS respostas_positivas
            FROM fct_avaliacoes
            WHERE resposta_valida = 1
            GROUP BY ALL
        """)
        aggregate_build_ms = 1000 * (perf_counter() - started)
        queries = {
            "detail": """
                SELECT professor_id,
                       COUNT(*) AS validas,
                       SUM(resposta_positiva) AS positivas
                FROM fct_avaliacoes
                WHERE resposta_valida = 1
                GROUP BY professor_id ORDER BY professor_id
            """,
            "aggregate": """
                SELECT professor_id,
                       SUM(total_respostas) AS validas,
                       SUM(respostas_positivas) AS positivas
                FROM agg_distribuicao_notas
                GROUP BY professor_id ORDER BY professor_id
            """,
        }
        reference = con.execute(queries["detail"]).fetchall()
        assert sum(row[1] for row in reference) == valid_rows
        assert reference == con.execute(queries["aggregate"]).fetchall(), (
            "Queries returned different CSAT numerators or denominators"
        )
        aggregate_rows = con.execute(
            "SELECT count(*) FROM agg_distribuicao_notas"
        ).fetchone()[0]
        # Warm both queries before measuring; alternate their order each round.
        for query in queries.values():
            con.execute(query).fetchall()
        timings = {key: [] for key in queries}
        for index in range(repetitions):
            order = ("detail", "aggregate") if index % 2 == 0 else ("aggregate", "detail")
            for key in order:
                started = perf_counter()
                result = con.execute(queries[key]).fetchall()
                timings[key].append(1000 * (perf_counter() - started))
                assert result == reference
        detail_ms = median(timings["detail"])
        agg_ms = median(timings["aggregate"])
        return {
            "duckdb_version": duckdb.__version__,
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "threads": threads,
            "total_rows": total_rows,
            "valid_rows": valid_rows,
            "aggregate_rows": aggregate_rows,
            "groups_checked": len(reference),
            "equivalent_results": True,
            "repetitions": repetitions,
            "aggregate_build_ms": round(aggregate_build_ms, 3),
            "detail_query_median_ms": round(detail_ms, 3),
            "aggregate_query_median_ms": round(agg_ms, 3),
            "speedup_detail_over_aggregate": round(detail_ms / agg_ms, 3),
            "detail_samples_ms": [round(x, 3) for x in timings["detail"]],
            "aggregate_samples_ms": [round(x, 3) for x in timings["aggregate"]],
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--valid-rows", type=int, default=1_100_000)
    parser.add_argument("--repetitions", type=int, default=9)
    parser.add_argument("--threads", type=int, default=1)
    args = parser.parse_args()
    if min(args.valid_rows, args.repetitions, args.threads) < 1:
        parser.error("All numeric arguments must be positive.")
    print(json.dumps(benchmark(args.valid_rows, args.repetitions, args.threads),
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
