#!/usr/bin/env python3
"""Synchronize and audit the shared ecosystem design system across all static sites.

Single source of truth lives in ``Personal/site/``:
- ``eco-theme.css``
- ``eco-nav.js``

Usage:
    python3 Personal/site/sync_sites.py          # Sync SSOT files to all sites
    python3 Personal/site/sync_sites.py --check  # Fail non-zero on any drift
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = WORKSPACE_ROOT / "Personal" / "site"
SHARED_ASSETS = ("eco-theme.css", "eco-nav.js")
TARGET_SITES = (
    "Environment/site",
    "Foundation/site",
    "Research/site",
    "Research/Network Flow/site",
    "Research/Template/site",
    "Training/site",
    "Venture/site",
    "Training/PolyCTF/site",
    "Environment/Template/site",
)


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _normalized_lf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(
        description="Sincroniza ou audita eco-theme.css e eco-nav.js em todos os sites."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Apenas verifica paridade SHA-256 sem modificar arquivos.",
    )
    args = parser.parse_args(argv)

    src_data: dict[str, bytes] = {}
    src_hashes: dict[str, str] = {}
    src_norm_hashes: dict[str, str] = {}
    for asset in SHARED_ASSETS:
        src = SOURCE_DIR / asset
        if not src.is_file():
            print(f"ERRO: fonte ausente: {src}", file=sys.stderr)
            return 1
        try:
            raw = src.read_bytes()
        except OSError as exc:
            print(f"ERRO: falha ao ler fonte {src}: {exc}", file=sys.stderr)
            return 1
        src_data[asset] = raw
        src_hashes[asset] = _sha256_bytes(raw)
        src_norm_hashes[asset] = _sha256_bytes(_normalized_lf(raw))

    drifts = 0
    missing_dirs: list[str] = []
    copy_errors = 0
    synced = 0
    for rel in TARGET_SITES:
        dst_dir = WORKSPACE_ROOT / rel
        if not dst_dir.is_dir():
            print(f"ERRO: diretorio ausente: {rel}", file=sys.stderr)
            missing_dirs.append(rel)
            drifts += 1
            continue
        for asset in SHARED_ASSETS:
            src = SOURCE_DIR / asset
            dst = dst_dir / asset
            try:
                dst_raw = dst.read_bytes() if dst.is_file() else None
            except OSError as exc:
                print(f"ERRO: falha ao ler destino {rel}/{asset}: {exc}", file=sys.stderr)
                copy_errors += 1
                drifts += 1
                continue

            same = dst_raw is not None and _sha256_bytes(dst_raw) == src_hashes[asset]
            if same:
                continue

            eol_only = (
                dst_raw is not None
                and _sha256_bytes(_normalized_lf(dst_raw)) == src_norm_hashes[asset]
            )
            if args.check:
                suffix = " (EOL drift)" if eol_only else ""
                print(f"DRIFT: {rel}/{asset}{suffix}", file=sys.stderr)
                drifts += 1
            else:
                try:
                    shutil.copy2(src, dst)
                    synced += 1
                except OSError as exc:
                    print(f"ERRO: falha ao copiar {rel}/{asset}: {exc}", file=sys.stderr)
                    copy_errors += 1

    if args.check:
        if drifts:
            print(
                f"FALHA: {drifts} arquivo(s)/diretorio(s) fora de sincronia. "
                "Rode: python3 Personal/site/sync_sites.py",
                file=sys.stderr,
            )
            return 1
        print(f"OK: {len(TARGET_SITES) + 1} sites 100% sincronizados (SHA-256 identico).")
        return 0

    if missing_dirs or copy_errors:
        parts: list[str] = []
        if missing_dirs:
            parts.append(f"{len(missing_dirs)} diretorio(s) ausente(s): {', '.join(missing_dirs)}")
        if copy_errors:
            parts.append(f"{copy_errors} erro(s) de I/O")
        print(
            f"FALHA: {synced} arquivo(s) sincronizado(s), mas houve {'; '.join(parts)}.",
            file=sys.stderr,
        )
        return 1

    print(f"OK: {synced} arquivo(s) sincronizado(s) em {len(TARGET_SITES)} sites.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
