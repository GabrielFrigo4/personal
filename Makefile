.POSIX:
.SILENT:

MAKEFLAGS += --no-print-directory -s

# ----------------------------------------------------------------
# Makefile: Personal Hub Orchestrator
# ----------------------------------------------------------------

.PHONY: actions actions-audit actions-logs actions-logs-all actions-rerun actions-cancel help clone pull upgit status test audit format prettier lint-format hooks ci main clean

PRIVATE_REPOS = \
	"Identity/Resumes:GabrielFrigo4/resumes" \
	"Laboratory/Computer Systems:GabrielFrigo4/ComputerSystems" \
	"Laboratory/Symbolic Sorcery:GabrielFrigo4/symbolic-sorcery" \
	"Laboratory/ArqZoo:GabrielFrigo4/ArqZoo" \
	"Tools/Ollama Vision:GabrielFrigo4/ollama-vision"

PRETTIER_FIND = find . -type f \
	\( -name "*.md" -o -name "*.json" -o -name "*.jsonc" -o -name "*.yml" -o -name "*.yaml" -o -name "*.html" -o -name "*.css" \) \
	-not -path "*/.git/*" -not -path "*/.venv/*" -not -path "*/node_modules/*" \
	-not -path "*/var/*" -not -path "*/tmp/*" -not -path "*/build/*" -not -path "*/dist/*" \
	-not -path "*/target/*" -not -path "*/.cache/*" -not -path "*/Identity/Portfolio/*"

ACTIONS_REPOS = . Graphics/PyForm "Graphics/RNG Engine" Identity/Portfolio Identity/Profile Identity/Resumes Laboratory/ArqZoo "Laboratory/Computer Systems" "Laboratory/Symbolic Sorcery" "Systems/BSD Emacs" "Systems/BSD Library" "Systems/Orb Kernel" "Systems/Posix Socket" "Tools/Ollama Vision"
UI            = sh .scripts/ui.sh

### ================================
### HELP & DOCUMENTATION
### ================================
help:
	. ./.scripts/ui.sh; \
	printf "\n  Personal Hub — Orquestrador Soberano de Projetos Autorais & Sistemas\n"; \
	_ui_help_sec "Sincronização & Repositórios:"; \
	_ui_help_cmd "clone"          "Inicializa submódulos públicos e clona repositórios privados via SSH"; \
	_ui_help_cmd "main"           "Alterna todos os submódulos e repositórios clonados para a branch main"; \
	_ui_help_cmd "pull"           "Atualiza todos os submódulos e repositórios com o GitHub"; \
	_ui_help_cmd "upgit"          "Atualiza todos os repositórios Git encontrados recursivamente"; \
	_ui_help_sec "Diagnóstico & Status:"; \
	_ui_help_cmd "status"         "Exibe status Git resumido dos ecossistemas públicos e privados"; \
	_ui_help_cmd "hooks"          "Configura e aplica permissões canônicas em .githooks"; \
	_ui_help_sec "Qualidade & Testes:"; \
	_ui_help_cmd "test"           "Valida integridade e sintaxe de shell scripts"; \
	_ui_help_cmd "audit"          "Executa auditoria estática de integridade, submódulos e padrões"; \
	_ui_help_cmd "format"         "Formata recursivamente arquivos (MD, JSON, YAML, HTML, CSS) exceto OSS"; \
	_ui_help_cmd "prettier"       "Formata recursivamente arquivos (MD, JSON, YAML, HTML, CSS) exceto OSS"; \
	_ui_help_cmd "lint-format"    "Valida formatação recursiva sem alterar arquivos"; \
	_ui_help_cmd "ci"             "Executa pipeline local completa de validação"; \
	_ui_help_sec "Manutenção & Limpeza:"; \
	_ui_help_cmd "clean"          "Remove artefatos temporários, caches e ambientes virtuais (.venv)"; \
	_ui_help_sec "CI/CD & GitHub Actions:"; \
	_ui_help_cmd "actions"          "Resumo enxuto dos últimos runs de CI/CD (via gh)"; \
	_ui_help_cmd "actions-audit"    "Auditoria estruturada de CI/CD (jobs, falhas e sinais)"; \
	_ui_help_cmd "actions-logs"     "Exibe logs de falha dos últimos runs (via gh)"; \
	_ui_help_cmd "actions-logs-all" "Exibe log completo de todos os últimos runs (via gh)"; \
	_ui_help_cmd "actions-rerun"    "Re-executa apenas jobs falhos/cancelados"; \
	_ui_help_cmd "actions-cancel"   "Cancela todos os runs ativos/travados"; \
	printf '\n'

### ================================
### REPOSITORIES ORCHESTRATION
### ================================
clone:
	$(UI) step "Inicializando submódulos públicos..."
	git submodule update --init --recursive
	$(UI) ok "Submódulos públicos inicializados!"
	echo "🔐 Verificando repositórios privados..."
	for entry in $(PRIVATE_REPOS); do \
		dir=$${entry%%:*}; \
		repo=$${entry##*:}; \
		if [ -e "$$dir/.git" ]; then \
			$(UI) info "$$dir já clonado."; \
		elif git clone "git@github.com:$$repo.git" "$$dir" 2> "/dev/null"; then \
			$(UI) ok "$$dir clonado com sucesso via SSH!"; \
		elif gh repo clone "$$repo" "$$dir" 2> "/dev/null"; then \
			$(UI) ok "$$dir clonado com sucesso via gh CLI!"; \
		else \
			$(UI) warn "$$dir: clone falhou (verifique SSH ou login no gh)."; \
		fi; \
	done
	echo ""
	$(MAKE) main
	echo "🎉 Personal pronto!"

main:
	echo "🌿 Alternando ecossistema para a branch main..."
	git submodule foreach --quiet --recursive 'git checkout main 2> "/dev/null" || git switch main 2> "/dev/null" || true'
	for entry in $(PRIVATE_REPOS); do \
		r=$${entry%%:*}; \
		case "$$r" in */OSS/*|OSS/*) continue ;; esac; \
		if [ -e "$$r/.git" ]; then \
			echo "  🌿 $$r -> main"; \
			git -C "$$r" checkout main 2> "/dev/null" || git -C "$$r" switch main 2> "/dev/null" || $(UI) warn "$$r: falha ao alternar para main."; \
		else \
			echo "  ⏭️  $$r: não clonado, pulando."; \
		fi; \
	done
	$(UI) ok "Repositórios ativos configurados na branch main!"
pull: main
	$(UI) step "Sincronizando submódulos públicos..."
	git submodule foreach --quiet --recursive 'echo "⬇️  Pulling $$sm_path..."; git pull --ff-only 2> "/dev/null" || git pull 2> "/dev/null" || $(UI) warn "Falha ao atualizar $$sm_path"'
	echo "⬇️  Atualizando repositórios privados..."
	for entry in $(PRIVATE_REPOS); do \
		r=$${entry%%:*}; \
		case "$$r" in */OSS/*|OSS/*) continue ;; esac; \
		if [ -e "$$r/.git" ]; then \
			echo "⬇️  Pulling $$r..."; \
			git -C "$$r" pull --ff-only 2> "/dev/null" || git -C "$$r" pull || $(UI) warn "Falha ao atualizar $$r"; \
		fi; \
	done
	$(UI) ok "Sincronização concluída!"
upgit:
	$(UI) step "Atualizando repositórios Git..."
	find . \( -type d -name ".git" -print -prune \) -o \( -type f -name ".git" -print \) 2> "/dev/null" | awk '{ n=split($$0, a, "/"); print n, $$0 }' | sort -n -k1,1 | cut -d' ' -f2- | while read -r g; do \
		d="$$(dirname "$$g")"; \
		case "$$d" in */OSS/*|OSS/*) continue ;; esac; \
		echo "# ----------------------------------------------------------------"; \
		echo "# $$d"; \
		echo "# ----------------------------------------------------------------"; \
		git -C "$$d" pull --ff-only 2> "/dev/null" || git -C "$$d" pull || $(UI) warn "Falha ao atualizar $$d"; \
		echo ""; \
	done
	$(UI) ok "Repositórios Git atualizados!"
status:
	echo "=== 🌐 Submódulos Públicos ==="
	git submodule status
	echo ""
	echo "=== 🔒 Repositórios Privados ==="
	for entry in $(PRIVATE_REPOS); do \
		r=$${entry%%:*}; \
		if [ -e "$$r/.git" ]; then \
			echo "[$$(git -C "$$r" branch --show-current 2> "/dev/null" || echo "detached")] $$r:"; \
			git -C "$$r" status -s; \
		else \
			echo "[não clonado] $$r (privado)"; \
		fi; \
	done

### ================================
### QUALITY GATES & AUDIT
### ================================
hooks:
	chmod 0755 .githooks/* 2> "/dev/null" || true
	git config core.hooksPath .githooks 2> "/dev/null" || true
	$(UI) ok "Hooks configurados com sucesso em .githooks!"
test:
	$(UI) step "Validando integridade e scripts de automação..."
	find . -type f -name "*.sh" -not -path "*/.git/*" -not -path "*/.venv/*" -not -path "*/node_modules/*" -exec sh -n {} +
	if [ -d ".githooks" ]; then \
		find .githooks -type f -exec sh -n {} +; \
	fi
	$(UI) ok "Validação de sintaxe aprovada!"
audit: test
	$(UI) step "Executando auditoria estática de integridade e padrões..."
	git submodule status | while read -r sha path rest; do \
		case "$$sha" in \
			U*) $(UI) err "Conflito no submódulo: $$path" >&2; exit 1 ;; \
		esac; \
	done
	if [ -d ".githooks" ]; then \
		for h in .githooks/*; do \
			if [ -f "$$h" ] && [ ! -x "$$h" ]; then \
				$(UI) err "Gancho sem permissão executável: $$h" >&2; \
				exit 1; \
			fi; \
		done; \
	fi
	for entry in $(PRIVATE_REPOS); do \
		r=$${entry%%:*}; \
		if ! grep -Fxq "$$r/" .gitignore 2> "/dev/null" && ! grep -Fxq "/$$r/" .gitignore 2> "/dev/null" && ! grep -Fxq "$$r" .gitignore 2> "/dev/null"; then \
			$(UI) err "Repositório privado ausente do .gitignore: $$r" >&2; \
			exit 1; \
		fi; \
	done
	_tmp=$$(git ls-files | grep -E '(__pycache__/|\.pyc$$|\.DS_Store$$|\.bak$$|\.swp$$|\.tmp$$)' || true); \
	if [ -n "$$_tmp" ]; then \
		$(UI) err "Arquivos temporários rastreados: $$_tmp" >&2; \
		exit 1; \
	fi
	git ls-files | while IFS= read -r p; do \
		if [ -f "$$p" ] && grep -q -E '^(<<<<<<< |>>>>>>> )' "$$p" 2> "/dev/null"; then \
			$(UI) err "Marcador de conflito encontrado em: $$p" >&2; \
			exit 1; \
		fi; \
	done
	$(UI) ok "Auditoria estática aprovada!"
format:
	$(UI) step "Formatando arquivos (MD, JSON, YAML, HTML, CSS) com Prettier recursivamente (exceto OSS)..."
	_run() { $(PRETTIER_FIND) -exec "$$@" --write {} +; }; \
	if command -v prettier > "/dev/null" 2>&1; then \
		_run prettier; \
	elif command -v npx > "/dev/null" 2>&1; then \
		_run npx --yes prettier; \
	else \
		$(UI) warn "Prettier não encontrado no PATH."; \
		exit 0; \
	fi; \
	if [ -f "Identity/Portfolio/Makefile" ]; then \
		(cd Identity/Portfolio && $(MAKE) format 2> "/dev/null" || true); \
	fi; \
	$(UI) ok "Todos os arquivos do Personal foram formatados recursivamente (exceto OSS)!"
prettier: format

lint-format:
	$(UI) step "Validando formatação (MD, JSON, YAML, HTML, CSS) com Prettier..."
	_run() { $(PRETTIER_FIND) -exec "$$@" --check {} +; }; \
	if command -v prettier > "/dev/null" 2>&1; then \
		_run prettier || exit 1; \
	elif command -v npx > "/dev/null" 2>&1; then \
		_run npx --yes prettier || exit 1; \
	else \
		$(UI) info "Prettier não instalado; pulando validação."; \
		exit 0; \
	fi; \
	if [ -f "Identity/Portfolio/Makefile" ] && [ -d "Identity/Portfolio/node_modules" ]; then \
		(cd Identity/Portfolio && $(MAKE) lint 2> "/dev/null" || true); \
	fi; \
	$(UI) ok "Formatação 100% em conformidade!"
ci: test audit lint-format status
	$(UI) ok "Pipeline local aprovada!"
### ================================
### CLEANUP
### ================================
clean:
	$(UI) step "Limpando artefatos, caches e ambientes virtuais em todos os módulos do Personal..."
	git submodule foreach --quiet --recursive '[ -f Makefile ] && (cd . && $(MAKE) clean 2> "/dev/null" || true)' 2> "/dev/null" || true
	for entry in $(PRIVATE_REPOS); do \
		r=$${entry%%:*}; \
		case "$$r" in */OSS/*|OSS/*) continue ;; esac; \
		if [ -e "$$r/Makefile" ]; then \
			(cd "$$r" && $(MAKE) clean) 2> "/dev/null" || true; \
		fi; \
	done
	rm -rf .venv
	find . -type d -name "__pycache__" -exec rm -rf {} + 2> "/dev/null" || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2> "/dev/null" || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2> "/dev/null" || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2> "/dev/null" || true
	$(UI) ok "Limpeza do Personal concluída!"

### ================================
### GITHUB ACTIONS CLI
### ================================
actions:
	PYTHONDONTWRITEBYTECODE=1 python3 .scripts/actions.py summary $(ACTIONS_REPOS)

actions-audit:
	PYTHONDONTWRITEBYTECODE=1 python3 .scripts/actions.py audit $(ACTIONS_REPOS)

actions-logs:
	PYTHONDONTWRITEBYTECODE=1 python3 .scripts/actions.py logs-failed $(ACTIONS_REPOS)

actions-logs-all:
	PYTHONDONTWRITEBYTECODE=1 python3 .scripts/actions.py logs-all $(ACTIONS_REPOS)

actions-rerun:
	PYTHONDONTWRITEBYTECODE=1 python3 .scripts/actions.py rerun $(ACTIONS_REPOS)

actions-cancel:
	PYTHONDONTWRITEBYTECODE=1 python3 .scripts/actions.py cancel $(ACTIONS_REPOS)

sync-template:
	if [ -n "$(ONLY)" ]; then \
		PYTHONDONTWRITEBYTECODE=1 python3 -B .scripts/sync-template.py --workspace-root . --only "$(ONLY)"; \
	else \
		PYTHONDONTWRITEBYTECODE=1 python3 -B .scripts/sync-template.py --workspace-root .; \
	fi

sync-template-check:
	if [ -n "$(ONLY)" ]; then \
		PYTHONDONTWRITEBYTECODE=1 python3 -B .scripts/sync-template.py --check --workspace-root . --only "$(ONLY)"; \
	else \
		PYTHONDONTWRITEBYTECODE=1 python3 -B .scripts/sync-template.py --check --workspace-root .; \
	fi
