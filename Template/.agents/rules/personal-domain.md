---
description: Regras de domínio Personal Hub para isolamento multi-stack, conformidade XDG, compatibilidade BSD/OpenRC e proteção de dados pessoais.
globs: "**/*"
always_on: true
---

# Padrões de Domínio — Personal Hub (Multi-Stack & Soberania)

Projetos derivados do `Personal/Template` abrangem múltiplas stacks independentes (C/C++, Rust, Python, SvelteKit, Common Lisp, LaTeX), além de sistemas BSD, ferramentas locais e identidade pública.

## 1. Isolamento Multi-Stack

- Cada projeto declara explicitamente sua própria toolchain, dependências e comandos de teste no `README.md` e `Makefile` local.
- Não force flags, runtimes ou diretórios de uma stack (ex.: `node_modules/`, `target/`, `build/`) sobre projetos de outra stack.
- Mantenha artefatos gerados e caches estritamente isolados e ignorados no `.gitignore`.

## 2. XDG Base Directory & Compatibilidade BSD/OpenRC

- Ferramentas e aplicações locais seguem a especificação XDG (`XDG_CONFIG_HOME`, `XDG_DATA_HOME`, `XDG_CACHE_HOME`, `XDG_STATE_HOME`) com fallbacks padrão sob `$HOME`.
- Preserve compatibilidade com serviços OpenRC (`#!/sbin/openrc-run` é aceito pela política de shebangs) e ambientes FreeBSD/OpenBSD/Linux/Windows.
- Scripts de shell e Makefiles permanecem portáveis em POSIX `sh`, evitando extensões GNU exclusivas em rotinas de instalação e manutenção.

## 3. Privacidade, Caminhos & Hermetismo

- Nunca grave caminhos absolutos pessoais, tokens, chaves ou dados sensíveis em código, fixtures ou documentação versionada.
- Utilize resolução dinâmica de diretórios (`$WORKSPACE_DIR`, raiz Git ou argumentos explícitos) e mantenha `0700`/`0600` em arquivos privados.
- Remover `.agents/` não pode afetar build, testes, hooks nem execução do projeto.

## 4. Documentação, Qualidade & Publicação

- Atualize o `README.md` ao alterar comandos de build, dependências, portas locais ou variáveis de ambiente.
- Valide alterações locais com `make ci` antes de commitar e preserve commits atômicos no padrão Conventional Commits.
- Para sites estáticos vinculados ao ecossistema, mantenha os ativos compartilhados em sincronia via `Personal/site/sync_sites.py --check`.
