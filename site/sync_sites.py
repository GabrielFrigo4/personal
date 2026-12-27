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


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sincroniza ou audita eco-theme.css e eco-nav.js em todos os sites."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Apenas verifica paridade SHA-256 sem modificar arquivos.",
    )
    args = parser.parse_args(argv)

    src_hashes: dict[str, str] = {}
    for asset in SHARED_ASSETS:
        src = SOURCE_DIR / asset
        if not src.is_file():
            print(f"ERRO: fonte ausente: {src}", file=sys.stderr)
            return 1
        src_hashes[asset] = _sha256(src)

    drifts = 0
    synced = 0
    for rel in TARGET_SITES:
        dst_dir = WORKSPACE_ROOT / rel
        if not dst_dir.is_dir():
            print(f"AVISO: diretorio ausente: {rel}", file=sys.stderr)
            drifts += 1
            continue
        for asset in SHARED_ASSETS:
            src = SOURCE_DIR / asset
            dst = dst_dir / asset
            same = dst.is_file() and _sha256(dst) == src_hashes[asset]
            if same:
                continue
            if args.check:
                print(f"DRIFT: {rel}/{asset}")
                drifts += 1
            else:
                shutil.copy2(src, dst)
                synced += 1

    if args.check:
        if drifts:
            print(f"FALHA: {drifts} arquivo(s) fora de sincronia. Rode: python3 Personal/site/sync_sites.py")
            return 1
        print(f"OK: {len(TARGET_SITES) + 1} sites 100% sincronizados (SHA-256 identico).")
        return 0

    print(f"OK: {synced} arquivo(s) sincronizado(s) em {len(TARGET_SITES)} sites.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
