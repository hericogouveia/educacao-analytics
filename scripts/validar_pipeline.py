import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def executar_dbt(comando, arquivo, ambiente, temporario):

    target = temporario / arquivo.replace(".json", "")

    resultado = subprocess.run(
        [
            "dbt",
            *comando,
            "--profiles-dir", str(ROOT / "config"),
            "--target-path", str(target),
            "--log-path", str(temporario / "logs")
        ],
        cwd=ROOT / "transformation",
        env=ambiente
    )

    origem = target / arquivo

    if origem.exists():

        dados = json.loads(origem.read_text(encoding="utf-8"))
        invocation_id = dados["metadata"]["invocation_id"]

        destino = ROOT / "monitoring" / "runs" / invocation_id
        destino.mkdir(parents=True, exist_ok=True)

        shutil.copy2(origem, destino / arquivo)

        manifest = target / "manifest.json"

        if manifest.exists():
            shutil.copy2(manifest, destino / "manifest.json")

    resultado.check_returncode()


def main():

    with tempfile.TemporaryDirectory(
        prefix="educacao-ci-"
    ) as diretorio:

        temporario = Path(diretorio)

        ambiente = os.environ.copy()
        ambiente["EDUCACAO_DB_PATH"] = str(
            temporario / "educacao_ci.duckdb"
        )

        print("Iniciando ingestao de teste...", flush=True)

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

        executar_dbt(["build"], "run_results.json", ambiente, temporario)

        print("Executando testes de integracao da API...", flush=True)

        subprocess.run(
            [
                sys.executable,
                "-m", "unittest",
                "discover",
                "-s", "tests",
                "-p", "test_*.py",
                "-v"
            ],
            cwd=ROOT,
            env=ambiente,
            check=True
        )

        print("Pipeline validado com sucesso!")


if __name__ == "__main__":
    main()