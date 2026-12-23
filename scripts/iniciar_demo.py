import argparse
import os
import subprocess
import sys
import tempfile

from pathlib import Path
from validar_pipeline import ROOT, executar_dbt


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    with tempfile.TemporaryDirectory(
        prefix="educacao-demo-"
    ) as diretorio:

        temporario = Path(diretorio)

        ambiente = os.environ.copy()
        ambiente["EDUCACAO_DB_PATH"] = str(
            temporario / "educacao_demo.duckdb"
        )

        print("Preparando dados da demonstracao...", flush=True)

        subprocess.run(
            [
                sys.executable,
                str(ROOT / "ingestion" / "load_data.py")
            ],
            cwd=ROOT,
            env=ambiente,
            check=True
        )

        executar_dbt(
            ["source", "freshness"],
            "sources.json",
            ambiente,
            temporario
        )

        executar_dbt(
            ["build"],
            "run_results.json",
            ambiente,
            temporario
        )

        print("Iniciando aplicacao...", flush=True)
        print(f"http://localhost:{args.port}/dashboard/", flush=True)

        subprocess.run(
            [
                sys.executable,
                "-m", "uvicorn",
                "api.main:app",
                "--host", args.host,
                "--port", str(args.port)
            ],
            cwd=ROOT,
            env=ambiente,
            check=True
        )


if __name__ == "__main__":
    main()