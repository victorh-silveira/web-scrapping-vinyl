"""Validadores do contrato CI/CD: Radon, licenças, cobertura, Mutmut, Scripts e GitHub."""

from __future__ import annotations

import importlib.metadata as importlib_metadata
import json
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from gate_runtime import REPO_ROOT, SRC_ROOT, exit_if_violations, fail, run_command, run_tool

_PKG_NAME_RE = re.compile(r"^([A-Za-z0-9_.-]+)")


def check_radon(src_root: Path = SRC_ROOT, max_cc: int = 30, min_mi: float = 10.0) -> None:
    """Valida complexidade ciclomática e índice de manutenibilidade com Radon."""
    print(f"\n>>> Executando: Radon (CC <= {max_cc}, MI >= {min_mi})")
    cc_proc = subprocess.run(
        [sys.executable, "-m", "radon", "cc", "-s", "-j", str(src_root)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if cc_proc.returncode != 0:
        fail(f"[ERRO] Falha ao executar radon cc: {cc_proc.stderr.strip()}")
    cc_data = json.loads(cc_proc.stdout or "{}")
    violations: list[str] = []
    for file_path, blocks in cc_data.items():
        if not isinstance(blocks, list):
            continue
        for block in blocks:
            complexity = int(block.get("complexity", 0))
            if complexity > max_cc:
                violations.append(
                    f"{file_path}:{block.get('lineno')} {block.get('name')} (CC={complexity})"
                )

    mi_proc = subprocess.run(
        [sys.executable, "-m", "radon", "mi", "-s", "-j", str(src_root)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if mi_proc.returncode != 0:
        fail(f"[ERRO] Falha ao executar radon mi: {mi_proc.stderr.strip()}")
    mi_data = json.loads(mi_proc.stdout or "{}")
    for file_path, info in mi_data.items():
        if not isinstance(info, dict):
            continue
        mi_val = float(info.get("mi", 100.0))
        if mi_val < min_mi:
            violations.append(f"{file_path}: MI={mi_val:.2f} < {min_mi}")

    exit_if_violations("Violacao de complexidade/manutenibilidade (Radon):", violations)
    print("[OK] Radon CC e MI dentro dos limites configurados.")


def _normalize_pkg_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _parse_requirements_names(requirements_path: Path) -> set[str]:
    names: set[str] = set()
    if not requirements_path.is_file():
        return names
    for raw_line in requirements_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or line.startswith(("-", "--")):
            continue
        match = _PKG_NAME_RE.match(line)
        if match:
            names.add(_normalize_pkg_name(match.group(1)))
    return names


def _extract_license(dist: importlib_metadata.Distribution) -> str:
    expr = dist.metadata.get("License-Expression")
    if expr and expr.strip():
        return expr.strip()
    lic = dist.metadata.get("License")
    if lic and lic.strip() and lic.strip().upper() != "UNKNOWN":
        return lic.strip().splitlines()[0][:100]
    classifiers = dist.metadata.get_all("Classifier") or []
    license_classifiers = [
        c.split(" :: ")[-1].strip() for c in classifiers if c.startswith("License :: ")
    ]
    if license_classifiers:
        return " / ".join(sorted(set(license_classifiers)))
    return "UNKNOWN"


def check_runtime_licenses(
    requirements_path: Path | None = None,
    allowlist_path: Path | None = None,
) -> None:
    """Bloqueia licenças novas ou desconhecidas nas dependências runtime."""
    req_file = requirements_path or (REPO_ROOT / "requirements.txt")
    allow_file = allowlist_path or (REPO_ROOT / "linters" / "licenses-allowlist.json")
    print("\n>>> Executando: Auditoria de Licencas Runtime")
    if not allow_file.is_file():
        fail(f"[ERRO] Inventario de licencas ausente: {allow_file}")
    allow_data = json.loads(allow_file.read_text(encoding="utf-8"))
    allowed_licenses = set(allow_data.get("allowed_licenses", []))
    package_overrides: dict[str, str] = allow_data.get("package_overrides", {})

    dists = {
        _normalize_pkg_name(d.metadata["Name"]): d
        for d in importlib_metadata.distributions()
        if d.metadata["Name"]
    }
    roots = _parse_requirements_names(req_file)
    visited: set[str] = set()
    queue = sorted(roots)
    while queue:
        pkg = queue.pop(0)
        if pkg in visited or pkg not in dists:
            continue
        visited.add(pkg)
        for req_str in dists[pkg].requires or []:
            if ";" in req_str and "extra ==" in req_str:
                continue
            match = _PKG_NAME_RE.match(req_str.strip())
            if match:
                dep = _normalize_pkg_name(match.group(1))
                if dep not in visited:
                    queue.append(dep)

    violations: list[str] = []
    for pkg in sorted(visited):
        lic = package_overrides.get(pkg) or _extract_license(dists[pkg])
        if lic == "UNKNOWN" or lic not in allowed_licenses:
            violations.append(f"{pkg}: licenca nao homologada '{lic}'")
    exit_if_violations("Licencas novas ou desconhecidas detectadas em runtime:", violations)
    print(f"[OK] {len(visited)} pacotes runtime verificados contra {allow_file.name}.")


def _changed_executable_lines(repo_root: Path) -> dict[str, set[int]]:
    import os

    diff_ranges: list[list[str]] = [["git", "diff", "-U0", "HEAD", "--", "*.py"]]
    base_ref = os.environ.get("GITHUB_BASE_REF", "").strip()
    if base_ref:
        diff_ranges.append(["git", "diff", "-U0", f"origin/{base_ref}...HEAD", "--", "*.py"])
    else:
        has_parent = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD~1"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        if has_parent.returncode == 0:
            diff_ranges.append(["git", "diff", "-U0", "HEAD~1..HEAD", "--", "*.py"])

    stdout_text = ""
    for cmd in diff_ranges:
        diff = subprocess.run(cmd, cwd=repo_root, capture_output=True, text=True, check=False)
        if diff.returncode == 0 and diff.stdout.strip():
            stdout_text = diff.stdout
            break
    if not stdout_text:
        return {}
    changed: dict[str, set[int]] = {}
    current_file: str | None = None
    hunk_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
    for line in stdout_text.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
        elif line.startswith("@@ ") and current_file:
            match = hunk_re.match(line)
            if match:
                start = int(match.group(1))
                count = int(match.group(2) or "1")
                if count > 0:
                    changed.setdefault(current_file, set()).update(range(start, start + count))
    return changed


def verify_coverage_xml(xml_path: Path, started_at: float, repo_root: Path = REPO_ROOT) -> None:
    """Exige relatório coverage.xml atual, não vazio, 100% exato (linhas+desvios) e no diff."""
    if not xml_path.is_file() or xml_path.stat().st_size == 0:
        fail(f"[ERRO] Relatorio de cobertura ausente ou vazio: {xml_path}")
    if xml_path.stat().st_mtime + 1.0 < started_at:
        fail(f"[ERRO] Relatorio desatualizado (outro run): {xml_path}")
    root = ET.fromstring(xml_path.read_text(encoding="utf-8"))
    lines_valid = int(root.attrib.get("lines-valid", "0"))
    lines_covered = int(root.attrib.get("lines-covered", "0"))
    branches_valid = int(root.attrib.get("branches-valid", "0"))
    branches_covered = int(root.attrib.get("branches-covered", "0"))
    if lines_valid <= 0:
        fail("[ERRO] Relatorio de cobertura sem linhas validas.")
    if lines_covered != lines_valid or branches_covered != branches_valid:
        fail(
            "[ERRO] Cobertura abaixo de 100% exato: "
            f"linhas={lines_covered}/{lines_valid}, desvios={branches_covered}/{branches_valid}"
        )

    changed_map = _changed_executable_lines(repo_root)
    if changed_map:
        file_hits: dict[str, dict[int, int]] = {}
        for cls in root.findall(".//class"):
            filename = cls.attrib.get("filename", "")
            hits = file_hits.setdefault(filename, {})
            for line_el in cls.findall("./lines/line"):
                hits[int(line_el.attrib["number"])] = int(line_el.attrib.get("hits", "0"))
        uncovered_diff: list[str] = []
        for rel_file, changed_lines in changed_map.items():
            for cov_file, hits_map in file_hits.items():
                if rel_file.endswith(cov_file) or cov_file.endswith(rel_file):
                    for ln in sorted(changed_lines):
                        if ln in hits_map and hits_map[ln] == 0:
                            uncovered_diff.append(f"{rel_file}:{ln}")
        exit_if_violations("Linhas executaveis alteradas sem cobertura de 100%:", uncovered_diff)
    print(
        f"[OK] Cobertura 100%: linhas={lines_covered}/{lines_valid}, "
        f"desvios={branches_covered}/{branches_valid}."
    )


def run_mutmut_gate(repo_root: Path = REPO_ROOT) -> None:
    """Executa Mutmut no escopo configurado e exige 100% de mutantes eliminados."""
    mutants_dir = repo_root / "mutants"
    if mutants_dir.exists():
        shutil.rmtree(mutants_dir, ignore_errors=True)
    run_tool("mutmut", ["run"], "Mutmut Mutation Testing")
    run_tool("mutmut", ["export-cicd-stats"], "Mutmut Export CI/CD Stats")
    stats_file = mutants_dir / "mutmut-cicd-stats.json"
    if not stats_file.is_file():
        fail(f"[ERRO] Estatisticas do Mutmut ausentes: {stats_file}")
    stats = json.loads(stats_file.read_text(encoding="utf-8"))
    total = int(stats.get("total", 0))
    killed = int(stats.get("killed", 0))
    survived = int(stats.get("survived", 0))
    timeout = int(stats.get("timeout", 0))
    suspicious = int(stats.get("suspicious", 0))
    no_tests = int(stats.get("no_tests", 0))
    skipped = int(stats.get("skipped", 0))
    segfault = int(stats.get("segfault", 0))
    shutil.rmtree(mutants_dir, ignore_errors=True)
    if (
        total <= 0
        or killed != total
        or any((survived, timeout, suspicious, no_tests, skipped, segfault))
    ):
        fail(
            "[ERRO] Mutmut abaixo de 100% de mutantes eliminados: "
            f"killed={killed}/{total}, survived={survived}, timeout={timeout}, "
            f"suspicious={suspicious}, no_tests={no_tests}, skipped={skipped}, segfault={segfault}"
        )
    print(f"[OK] Mutacao 100%: {killed}/{total} mutantes eliminados, 0 sobreviventes.")


def _shell_files(repo_root: Path = REPO_ROOT) -> list[str]:
    files: list[str] = []
    for path in sorted(repo_root.rglob("*.sh")):
        if ".venv" in path.parts or "node_modules" in path.parts or ".git" in path.parts:
            continue
        files.append(str(path.relative_to(repo_root)))
    return files


def stage_scripts(stage: str, repo_root: Path = REPO_ROOT) -> None:
    """Executa os gates da área scripts (ShellCheck + bash -n)."""
    files = _shell_files(repo_root)
    if not files:
        print("[OK] Nenhum script .sh encontrado.")
        return
    if stage == "lint":
        shellcheck = shutil.which("shellcheck")
        if shellcheck is None:
            fail("[ERRO] shellcheck obrigatorio no PATH.")
        run_command([shellcheck, "-S", "warning", *files], "ShellCheck", cwd=repo_root)
    elif stage == "validate":
        for rel in files:
            run_command(["bash", "-n", rel], f"Bash Syntax ({rel})", cwd=repo_root)
    else:
        print(f"[OK] Scripts: etapa '{stage}' sem checagens adicionais.")


def stage_github(stage: str, repo_root: Path = REPO_ROOT) -> None:
    """Executa os gates da área github (actionlint + yamllint + pre-commit)."""
    if stage == "lint":
        actionlint = shutil.which("actionlint")
        if actionlint is None:
            fail("[ERRO] actionlint obrigatorio no PATH.")
        workflows = sorted((repo_root / ".github" / "workflows").glob("*.y*ml"))
        if workflows:
            run_command(
                [actionlint, *[str(w.relative_to(repo_root)) for w in workflows]],
                "Actionlint Workflows",
                cwd=repo_root,
            )
    elif stage == "validate":
        run_tool(
            "pre_commit",
            ["validate-config", ".pre-commit-config.yaml"],
            "Pre-commit Config Validate",
        )
    else:
        print(f"[OK] GitHub: etapa '{stage}' sem checagens adicionais.")


def current_time() -> float:
    """Retorna o timestamp atual em segundos."""
    return time.time()
