#!/usr/bin/env python3
"""Launcher portavel de preview local para os 8 sites estaticos do ecossistema.

Usa apenas a biblioteca padrao do Python 3.11+ (ThreadingHTTPServer + threads),
funcionando de forma identica no Windows, Linux e FreeBSD.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
import webbrowser


@dataclass(frozen=True, slots=True)
class SiteSpec:
    slug: str
    port: int
    rel_dir: str
    domain: str
    label: str


SITES: tuple[SiteSpec, ...] = (
    SiteSpec("portal", 8080, "Personal/site", "https://hub.gabrielfrigo.dev.br", "Personal Hub"),
    SiteSpec("env", 8081, "Environment/site", "https://env.gabrielfrigo.dev.br", "Environment Hub"),
    SiteSpec("fnd", 8082, "Foundation/site", "https://fnd.gabrielfrigo.dev.br", "Foundation Hub"),
    SiteSpec("lab", 8083, "Research/site", "https://lab.gabrielfrigo.dev.br", "Research Hub"),
    SiteSpec("edu", 8084, "Training/site", "https://edu.gabrielfrigo.dev.br", "Training Hub"),
    SiteSpec("vnt", 8085, "Venture/site", "https://vnt.gabrielfrigo.dev.br", "Venture Hub"),
    SiteSpec("ctf", 8090, "Training/PolyCTF/site", "https://ctf.gabrielfrigo.dev.br", "PolyCTF (app :7331)"),
    SiteSpec("flow", 8091, "Research/Network Flow/site", "https://flow.gabrielfrigo.dev.br", "Network Flow"),
)

ALIASES: dict[str, str] = {
    "personal": "portal",
    "home": "portal",
    "environment": "env",
    "foundation": "fnd",
    "research": "lab",
    "training": "edu",
    "venture": "vnt",
    "polyctf": "ctf",
    "network-flow": "flow",
}


class QuietHandler(SimpleHTTPRequestHandler):
    """Handler HTTP estatico silencioso para manter a saida do terminal limpa."""

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def parse_only(raw: str | None) -> list[SiteSpec]:
    if not raw:
        return list(SITES)

    by_slug = {site.slug: site for site in SITES}
    selected: list[SiteSpec] = []
    seen: set[str] = set()

    for part in raw.split(","):
        token = part.strip().lower()
        if not token:
            continue
        slug = ALIASES.get(token, token)
        if slug not in by_slug:
            valid = ", ".join(site.slug for site in SITES)
            raise ValueError(f"Slug desconhecido: '{token}'. Opcoes validas: {valid}")
        if slug not in seen:
            seen.add(slug)
            selected.append(by_slug[slug])

    if not selected:
        raise ValueError("Nenhum site valido informado em --only.")
    return selected


def print_table(sites: list[SiteSpec], host: str) -> None:
    slug_w = max(len("SLUG"), max(len(s.slug) for s in sites))
    label_w = max(len("PROJETO"), max(len(s.label) for s in sites))
    local_w = max(len("PREVIEW LOCAL"), max(len(f"http://{host}:{s.port}/") for s in sites))
    dom_w = max(len("DOMINIO CANONICO"), max(len(s.domain) for s in sites))

    header = (
        f"{'SLUG':<{slug_w}}  {'PROJETO':<{label_w}}  "
        f"{'PREVIEW LOCAL':<{local_w}}  {'DOMINIO CANONICO':<{dom_w}}  DIRETORIO"
    )
    sep = "-" * len(header)
    print("\nPreview local dos sites estaticos do ecossistema")
    print(sep)
    print(header)
    print(sep)
    for site in sites:
        local_url = f"http://{host}:{site.port}/"
        print(
            f"{site.slug:<{slug_w}}  {site.label:<{label_w}}  "
            f"{local_url:<{local_w}}  {site.domain:<{dom_w}}  {site.rel_dir}"
        )
    print(sep)
    print("Portas reservadas (apps dinamicos): 8092 OptiLaser | 8093 Portfolio SvelteKit | 8094 Jogo da Velha C23")
    print("Pressione Ctrl+C para encerrar todos os servidores.\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="preview.py",
        description=(
            "Sobe em paralelo os 8 sites estaticos do ecossistema "
            "(portas 8080-8085, 8090 e 8091) com Python 3.11+ stdlib."
        ),
    )
    open_group = parser.add_mutually_exclusive_group()
    open_group.add_argument(
        "--open",
        dest="open_browser",
        action="store_true",
        help="Abre os sites selecionados no navegador padrao.",
    )
    open_group.add_argument(
        "--no-open",
        dest="open_browser",
        action="store_false",
        help="Nao abre o navegador; apenas imprime a tabela de URLs e aguarda Ctrl+C (padrao).",
    )
    parser.set_defaults(open_browser=False)
    parser.add_argument(
        "--only",
        metavar="SLUGS",
        help="Filtra os sites por slug separados por virgula (ex.: --only flow,lab).",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Interface local de bind (padrao: 127.0.0.1).",
    )
    return parser


BROWSER_CANDIDATES: tuple[str, ...] = (
    "firefox",
    "chromium",
    "chromium-browser",
    "google-chrome",
    "chrome",
    "brave-browser",
    "librewolf",
    "msedge",
)


def _find_browser() -> str | None:
    for candidate in BROWSER_CANDIDATES:
        browser = shutil.which(candidate)
        if browser:
            return browser
    if sys.platform == "win32":
        win_roots = (
            os.environ.get("PROGRAMFILES"),
            os.environ.get("PROGRAMFILES(X86)"),
            os.environ.get("LOCALAPPDATA"),
        )
        win_rel_paths = (
            Path("Microsoft") / "Edge" / "Application" / "msedge.exe",
            Path("Google") / "Chrome" / "Application" / "chrome.exe",
        )
        for root in win_roots:
            if not root:
                continue
            for rel in win_rel_paths:
                candidate_path = Path(root) / rel
                if candidate_path.is_file():
                    return str(candidate_path)
    return None


def open_urls(urls: list[str]) -> None:
    """Abre todas as URLs numa unica chamada do navegador para evitar race condition no KDE 6."""
    if not urls:
        return
    browser = _find_browser()
    if browser:
        try:
            subprocess.Popen(
                [browser, *urls],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return
        except OSError:
            pass
    for idx, url in enumerate(urls):
        if idx > 0:
            time.sleep(0.35)
        webbrowser.open(url)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        selected = parse_only(args.only)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    workspace_root = Path(__file__).resolve().parents[2]
    servers: list[ThreadingHTTPServer] = []
    threads: list[threading.Thread] = []

    try:
        for site in selected:
            site_dir = workspace_root / site.rel_dir
            if not site_dir.is_dir():
                print(f"Erro: diretorio nao encontrado: {site_dir}", file=sys.stderr)
                return 1
            handler = partial(QuietHandler, directory=str(site_dir))
            server = ThreadingHTTPServer((args.host, site.port), handler)
            server.daemon_threads = True
            thread = threading.Thread(
                target=server.serve_forever,
                name=f"preview-{site.slug}-{site.port}",
                daemon=True,
            )
            servers.append(server)
            threads.append(thread)
            thread.start()

        print_table(selected, args.host)

        if args.open_browser:
            urls = [f"http://{args.host}:{site.port}/" for site in selected]
            open_urls(urls)

        while True:
            time.sleep(0.5)
    except OSError as exc:
        print(f"Erro ao abrir porta local: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nEncerrando servidores de preview...")
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
