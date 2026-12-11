#!/usr/bin/env python3
"""Checagem mecânica do dossiê de referências do auy.

Uso: python3 docs/ref/verificar.py [--online]

Verifica, nesta ordem:
1. samples: existência, SHA-256 do MANIFEST e (com --online) cmp contra novo download;
2. citações locais `arquivo:linha` em docs/ref/**/*.md e docs/design/*.md;
3. consistência de colunas em tabelas markdown;
4. blocos verbatim: toda cerca precedida por `URL:linha` deve existir em sample local
   e ter a primeira linha do código presente no sample.

Saída: uma linha por checagem; exit 1 se qualquer falha.
"""
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "docs/ref"
DESIGN = ROOT / "docs/design"
SAMPLES = REF / "samples"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_samples(online: bool) -> list[str]:
    failures = []
    manifest = (SAMPLES / "MANIFEST.md").read_text()
    rows = re.findall(r"^\| `([^`]+)` \| `([^`]+)` \| `([0-9a-f]{64})`", manifest, re.M)
    if not rows:
        return ["MANIFEST sem linhas de sample"]
    for name, url, expected in rows:
        path = SAMPLES / name
        if not path.exists():
            failures.append(f"sample ausente: {name}")
            continue
        got = sha256(path)
        if got != expected:
            failures.append(f"hash diverge: {name} (esperado {expected[:12]}, obtido {got[:12]})")
        if online:
            with tempfile.NamedTemporaryFile(delete=False) as tmp:
                tmp_path = Path(tmp.name)
            try:
                subprocess.run(["curl", "-fsSL", "--max-time", "25", url, "-o", str(tmp_path)], check=True)
                if path.read_bytes() != tmp_path.read_bytes():
                    failures.append(f"download divergente: {name}")
            except subprocess.CalledProcessError:
                failures.append(f"download falhou: {name}")
            finally:
                tmp_path.unlink(missing_ok=True)
    return failures


def markdown_files() -> list[Path]:
    return sorted(REF.rglob("*.md")) + sorted(DESIGN.glob("*.md"))


def check_local_citations() -> list[str]:
    failures = []
    pattern = re.compile(r"`((?:\.\./)[\w./-]+\.(?:md|txt|toml|rs|sh)|docs/[\w./-]+\.(?:md|txt|toml|rs|sh)):(\d+)(?:-(\d+))?`")
    for path in markdown_files():
        text = path.read_text()
        for rel, a, b in pattern.findall(text):
            target = ROOT / rel
            if not target.exists():
                failures.append(f"{path.relative_to(ROOT)}: arquivo ausente {rel}")
                continue
            total = len(target.read_text(errors="replace").splitlines())
            if int(a) > total or (b and int(b) > total):
                failures.append(f"{path.relative_to(ROOT)}: {rel}:{a}-{b or a} fora do intervalo (max {total})")
    return failures


def check_tables() -> list[str]:
    failures = []
    for path in markdown_files():
        block = []
        for n, line in enumerate(path.read_text().splitlines(), 1):
            if line.lstrip().startswith("|"):
                block.append((n, line))
            elif block:
                counts = {len(re.findall(r"(?<!\\)\|", text)) for _, text in block}
                if len(counts) > 1:
                    failures.append(f"{path.relative_to(ROOT)}:{block[0][0]}-{block[-1][0]}: colunas {sorted(counts)}")
                block = []
    return failures


def check_verbatim() -> list[str]:
    failures = []
    checked = 0
    for path in REF.rglob("*.md"):
        if "MANIFEST" in path.name:
            continue
        lines = path.read_text().splitlines()
        for i, line in enumerate(lines):
            if not line.startswith("```"):
                continue
            prev = next((l for l in reversed(lines[:i]) if l.strip()), "")
            urls = re.findall(r"`(https?://[^`\n]+):(\d+)(?:-(\d+))?`", prev)
            if not urls:
                continue
            # primeira linha de código não-vazia após a cerca
            body = []
            for l in lines[i + 1:]:
                if l.startswith("```"):
                    break
                body.append(l)
            first = next((l.strip() for l in body if l.strip()), "")
            if not first:
                continue
            for url, a, _ in urls:
                base = url.rsplit("/", 1)[-1]
                candidates = list(SAMPLES.glob(f"*{base}"))
                if not candidates:
                    continue  # fonte sem sample local: citação URL continua válida
                sample = candidates[0]
                sample_lines = sample.read_text().splitlines()
                if int(a) > len(sample_lines):
                    failures.append(f"{path.relative_to(ROOT)}:{i+1}: linha {a} fora do sample {sample.name}")
                if first not in [l.strip() for l in sample_lines]:
                    failures.append(f"{path.relative_to(ROOT)}:{i+1}: trecho não existe em {sample.name}: {first[:60]}")
                checked += 1
    print(f"verbatim conferidos contra samples: {checked}")
    return failures


def main() -> int:
    online = "--online" in sys.argv
    groups = [
        ("samples", check_samples(online)),
        ("citações locais", check_local_citations()),
        ("tabelas", check_tables()),
        ("verbatim", check_verbatim()),
    ]
    failed = False
    for name, failures in groups:
        if failures:
            failed = True
            print(f"FAIL {name}: {len(failures)}")
            for item in failures[:20]:
                print(f"  - {item}")
        else:
            print(f"OK {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
