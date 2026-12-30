# 🚀 {{PROJECT_NAME}}

> {{PROJECT_DESCRIPTION}}

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](#)
[![POSIX Compatible](https://img.shields.io/badge/POSIX-Compatible-success.svg)](#)
[![Status: Development](https://img.shields.io/badge/Status-Development-orange.svg)](#)

---

## 📖 Visão Geral

O **{{PROJECT_NAME}}** nasce a partir do scaffold soberano de camada 2 do hub `Personal`, cobrindo projetos multi-stack de gráficos, identidade (portfólio e currículos), laboratórios de sistemas/compiladores, ambientes BSD/OpenRC e ferramentas locais.

### 🌟 Arquitetura em Duas Camadas

- **Camada 1 (Base Universal):** governança, hooks `.githooks/`, CI (`.github/workflows/ci.yml`), scripts de auditoria (`.scripts/audit/`), runner cross-platform (`.scripts/{lib,hooks,tasks}/`) e utilitários (`_compat.py`, `_ui.py`, `ui.sh`, `actions.py`) sincronizados a partir de `Environment/Template`.
- **Camada 2 (Domínio `Personal`):** regras locais em `.agents/rules/personal-domain.md`, isolamento multi-stack, suporte a `#!/sbin/openrc-run`, respeito à especificação XDG Base Directory e smoke tests em `tests/test_template_smoke.py`.
- **Multi-SO por Padrão (7 Plataformas):** compatível com `Linux`, `FreeBSD`, `Windows`, `macOS`, `OpenBSD`, `NetBSD` e `illumos`.
- **Hermetismo de Produção:** `rm -rf .agents` preserva 100% da operação de build, testes, hooks e CI.

---

## ⚡ Início Rápido

### Pré-requisitos

- Toolchain nativa da stack do projeto (`C`/`C++`, `Rust`, `Python`, `SvelteKit`, `Common Lisp` ou `LaTeX`).
- Shell POSIX compatível (`zsh`, `bash`, FreeBSD `sh`, OpenBSD `ksh`).
- Git e Python `3.11+` (stdlib pura) para hooks, tarefas e auditorias.
- [Prettier](https://prettier.io/) (opcional, para formatação de Markdown e configs).

### Inicialização do Scaffold

```sh
sh init.sh "Nome do Projeto" "Descrição curta" "slug-do-app"
```

### Primeiros Passos

```sh
make hooks
make help
make build
make test
make ci
```

No Windows nativo sem `make`:

```sh
py -3 -B .scripts/tasks hooks
py -3 -B .scripts/tasks help
py -3 -B .scripts/tasks test
```

---

## 🛠️ Catálogo de Comandos do Makefile

```text
    make help                   Exibe o catálogo de comandos disponíveis
    make build                  Compila os artefatos em bin/ ou dist/
    make dev                    Executa a aplicação em modo interativo
    make check                  Valida sintaxe e tipos estaticamente
    make test                   Executa testes unitários e doctests
    make doctest                Executa doctests Python filtrados via AST
    make audit                  Executa a suíte canônica de auditoria estática
    make format                 Formata o código e documentação
    make prettier               Formata arquivos suportados com Prettier
    make lint                   Valida formatação com Prettier sem alterar arquivos
    make lint-format            Alias para lint (verificação Prettier)
    make hooks                  Configura e aplica permissões em .githooks/
    make ci                     Executa pipeline completa de validação local
    make clean                  Remove artefatos de build e arquivos temporários
```

---

## 🧭 Isolamento Multi-Stack & Compatibilidade BSD/OpenRC

| Stack         | Diretórios de Saída / Cache               | Regra de Isolamento                          |
| :------------ | :---------------------------------------- | :------------------------------------------- |
| `C` / `C++`   | `build/`, `bin/`                          | Sem artefatos soltos na raiz; flags estritas |
| `Rust`        | `target/`                                 | Manifesto `Cargo.toml` local por projeto     |
| `Python`      | `.venv/`, `__pycache__/`                  | Stdlib em automações; `-B` para zero cache   |
| `SvelteKit`   | `node_modules/`, `build/`, `.svelte-kit/` | Dependências locais fora do controle Git     |
| `Common Lisp` | `build/`, cache XDG                       | Sistemas ASDF isolados sem poluir `$HOME`    |
| `LaTeX`       | `build/`, `dist/`                         | Compilação isolada fora do diretório fonte   |

- **XDG Base Directory:** configurações, dados, estado e caches respeitam `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_STATE_HOME` e `XDG_CACHE_HOME` com fallback POSIX seguro.
- **BSD & OpenRC:** scripts em `#!/usr/bin/env sh` com `set -eu` e sem `sed -i`; `Makefile` compatível com `bmake`, `gmake` e `pdpmake`; serviços `#!/sbin/openrc-run` aceitos pela política estática em `.scripts/lib/policy.py`.
- **Privacidade:** zero caminhos absolutos pessoais, hostnames ou credenciais versionados.

---

## 🗂️ Estrutura do Repositório

```text
.
├── .agents/
│   └── rules/
│       ├── clean-code.md
│       ├── personal-domain.md
│       └── principles.md
├── .githooks/
│   ├── commit-msg
│   └── pre-commit
├── .github/
│   └── workflows/
│       └── ci.yml
├── .scripts/
│   ├── audit/
│   ├── hooks/
│   ├── lib/
│   ├── tasks/
│   ├── _compat.py
│   ├── _ui.py
│   ├── actions.py
│   └── ui.sh
├── tests/
│   └── test_template_smoke.py
├── .editorconfig
├── .gitattributes
├── .gitignore
├── .prettierignore
├── .prettierrc
├── AGENTS.md
├── CONTRIBUTING.md
├── init.sh
├── LICENSE
├── Makefile
├── PRINCIPLES.md
├── README.md
├── TODO.md
└── VERSION
```

---

## 📜 Governança & Licença

Este projeto segue as convenções definidas em [PRINCIPLES.md](PRINCIPLES.md), [AGENTS.md](AGENTS.md) e [CONTRIBUTING.md](CONTRIBUTING.md).

Distribuído sob licença aberta [MIT](LICENSE).
