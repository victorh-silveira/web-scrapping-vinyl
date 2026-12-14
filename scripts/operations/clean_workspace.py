"""Executor Single Source of Truth (SSOT) dos Quality Gates para execução local e CI."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

OPERATIONS = Path(__file__).resolve().parent
if str(OPERATIONS) not in sys.path:
    sys.path.insert(0, str(OPERATIONS))

from gate_runtime import AREA_STAGES, AREAS, STAGES, fail, use_repo_cwd  # noqa: E402
from python_gates import (  # noqa: E402
    stage_build,
    stage_clean,
    stage_lint,
    stage_security,
    stage_test,
    stage_validate,
)
from quality_checks import stage_github, stage_scripts  # noqa: E402


def _dispatch(area: str, stage: str, coverage_fail_under: int) -> None:
    if area not in AREA_STAGES:
        fail(f"[ERRO] Area '{area}' nao suportada")
    if stage == "clean":
        stage_clean()
        return
    if stage not in AREA_STAGES[area]:
        fail(f"[ERRO] Stage '{stage}' nao suportado para area '{area}'")
    if area == "scripts":
        stage_scripts(stage)
        return
    if area == "github":
        stage_github(stage)
        return
    if stage == "lint":
        stage_lint()
    elif stage == "validate":
        stage_validate()
    elif stage == "security":
        stage_security()
    elif stage in {"test", "pytest"}:
        stage_test(coverage_fail_under)
    else:
        stage_build()


def main() -> None:
    """Analisa argumentos CLI e executa o estágio de quality gate solicitado."""
    parser = argparse.ArgumentParser(description="Vinyl Scraper Clean Workspace Quality Gate")
    parser.add_argument("--area", choices=AREAS, default="python")
    parser.add_argument("--stage", required=True, choices=STAGES)
    parser.add_argument("--coverage-fail-under", type=int, choices=(100,), default=100)
    args = parser.parse_args()
    use_repo_cwd()
    try:
        _dispatch(args.area, args.stage, args.coverage_fail_under)
    except SystemExit:
        print(f"[FALHA] AREA={args.area} STAGE={args.stage}", file=sys.stderr)
        raise
    print(f"\n[SUCESSO] AREA={args.area} STAGE={args.stage} concluido com sucesso.")


if __name__ == "__main__":
    main()
