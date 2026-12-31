# 🚀 Personal Hub

> **Orquestrador Federado de Computação Gráfica, Sistemas, Ferramentas & Laboratório**<br />
> _O quartel-general de desenvolvimento autoral e exploração de sistemas de Gabriel Frigo._<br />
> 🌐 **Portal oficial:** [https://hub.gabrielfrigo.dev.br](https://hub.gabrielfrigo.dev.br) • **Portfólio:** [https://home.gabrielfrigo.dev.br](https://home.gabrielfrigo.dev.br)

<div align="center">

[![Site](https://img.shields.io/badge/Site-hub.gabrielfrigo.dev.br-0ea5e9?logo=googlechrome&logoColor=white)](https://hub.gabrielfrigo.dev.br)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![C / C++](https://img.shields.io/badge/Language-C_%2F_C++-00599C?logo=cplusplus&logoColor=white)](Systems/)
[![Rust](https://img.shields.io/badge/Language-Rust-DEA584?logo=rust&logoColor=white)](<Systems/Orbs Kernel/>)
[![CI](https://github.com/GabrielFrigo4/personal/actions/workflows/ci.yml/badge.svg)](https://github.com/GabrielFrigo4/personal/actions/workflows/ci.yml)
[![Ecosystem](https://img.shields.io/badge/Ecosystem-Federated_Hub-purple.svg)](https://github.com/GabrielFrigo4)

</div>

---

## 📖 Visão Geral

O repositório **Personal** reúne projetos autorais de computação gráfica, engenharia de sistemas, ferramentas especializadas, laboratórios de ciência da computação e identidade digital. Ele é estruturado em **5 categorias modulares limpas**:

```mermaid
flowchart TD
    subgraph PH ["🚀 Personal Hub"]
        direction TB
        GFX["🎨 Graphics<br/>RNG Engine (C23/C++23 • SDL3 • Lua) • PyForm (Python • ModernGL)"]
        SYS["⚙️ Systems<br/>Posix Socket • BSD Library (C23) • BSD Emacs (C23/SDL3) • Orbs Kernel (Rust+Lua)"]
        TLS["🛠️ Tools<br/>Ollama Vision (Python • OpenCV • Gemma 4 • PyQt6)"]
        LAB["🔬 Laboratory<br/>Computer Systems • Symbolic Sorcery • ArqZoo"]
        IDN["🌐 Identity<br/>Portfolio • GabrielFrigo4 • Resumes"]
    end
```

---

## 🧩 Os Componentes do Personal

| Categoria        | Módulo                                         | Foco & Responsabilidade                       | Tecnologias                            | Acesso / Repositório                                                            |
| :--------------- | :--------------------------------------------- | :-------------------------------------------- | :------------------------------------- | :------------------------------------------------------------------------------ |
| **`Graphics`**   | [**`RNG Engine`**](<Graphics/RNG Engine/>)     | Engine e runtime 2D/3D perto do metal         | C23/C++23, SDL3, SDL_GPU, Lua 5.5      | [`GabrielFrigo4/rng-engine`](https://github.com/GabrielFrigo4/rng-engine)       |
|                  | [**`PyForm`**](Graphics/PyForm/)               | Motor gráfico procedural e laboratório OpenGL | Python 3.12, ModernGL, GLFW, GLSL      | [`GabrielFrigo4/pyform`](https://github.com/GabrielFrigo4/pyform)               |
| **`Systems`**    | [**`Posix Socket`**](<Systems/Posix Socket/>)  | Servidor HTTP concorrente explorando FDs      | C23, POSIX.1, FreeBSD kqueue           | [`GabrielFrigo4/posix-socket`](https://github.com/GabrielFrigo4/posix-socket)   |
|                  | [**`BSD Library`**](<Systems/BSD Library/>)    | Standard BSD Libraries (SBL) em C23           | C23, bmake, BSD 3-Clause               | [`GabrielFrigo4/bsd-library`](https://github.com/GabrielFrigo4/bsd-library)     |
|                  | [**`BSD Emacs`**](<Systems/BSD Emacs/>)        | Arquitetura gráfica e kernel C23 + Lua        | C23, SDL3, SDL_GPU, Lua 5.5            | [`GabrielFrigo4/bsd-emacs`](https://github.com/GabrielFrigo4/bsd-emacs)         |
|                  | [**`Orbs Kernel`**](<Systems/Orbs Kernel/>)    | Microkernel assíncrono para Lua               | Rust, Tokio, Lua 5.5                   | [`GabrielFrigo4/orbs-kernel`](https://github.com/GabrielFrigo4/orbs-kernel)     |
| **`Tools`**      | **`Ollama Vision`**                            | Pipeline paleográfico local de manuscritos    | Python, OpenCV, Ollama, Gemma 4, PyQt6 | 🔒 Privado (clonável via `make clone`)                                          |
| **`Laboratory`** | **`Computer Systems`**                         | CS:APP Attack Lab e binários x86_64           | C, Assembly x86_64, GDB                | 🔒 Privado (clonável via `make clone`)                                          |
|                  | **`Symbolic Sorcery`**                         | Computação simbólica e homoiconicidade        | Common Lisp, SBCL                      | 🔒 Privado (clonável via `make clone`)                                          |
|                  | **`ArqZoo`**                                   | Estruturas de dados espaciais e fluxos        | Rust, Cargo                            | 🔒 Privado (clonável via `make clone`)                                          |
| **`Identity`**   | [**`Portfolio`**](Identity/Portfolio/)         | Site institucional e portfólio estático       | SvelteKit, Vite, Static                | [`GabrielFrigo4/portfolio`](https://github.com/GabrielFrigo4/portfolio)         |
|                  | [**`GabrielFrigo4`**](Identity/GabrielFrigo4/) | README especial do perfil do GitHub           | Markdown, Shields.io, Mermaid          | [`GabrielFrigo4/GabrielFrigo4`](https://github.com/GabrielFrigo4/GabrielFrigo4) |
|                  | **`Resumes`**                                  | Acervo de currículos e cartas de apresentação | LaTeX, Make, GitHub Actions            | 🔒 Privado (clonável via `make clone`)                                          |

---

## 🚀 Como Obter e Operar

Clonagem com submódulos públicos:

```sh
git clone --recursive "https://github.com/GabrielFrigo4/personal.git"
cd personal
```

Bootstrap completo (inclui repositórios privados via SSH):

```sh
make clone
```

### Operações com o Makefile

| Comando       | Descrição                                                        |
| :------------ | :--------------------------------------------------------------- |
| `make help`   | Exibe o catálogo interativo de comandos disponíveis              |
| `make clone`  | Inicializa submódulos públicos e clona repositórios privados     |
| `make status` | Exibe o status Git dos submódulos públicos e repositórios locais |
| `make pull`   | Atualiza todos os submódulos e repositórios com o GitHub         |
| `make test`   | Valida a integridade e sintaxe dos shell scripts e ganchos       |
| `make audit`  | Executa auditoria estática de integridade, submódulos e padrões  |
| `make format` | Formata recursivamente arquivos do hub com Prettier (exceto OSS) |
| `make ci`     | Executa a pipeline local completa de validação integrada         |
| `make hooks`  | Configura e ativa os ganchos Git locais com permissões `0755`    |
| `make clean`  | Remove caches, ambientes virtuais e artefatos temporários        |

---

## 📜 Governança e Princípios

- **Princípios de Engenharia:** Consulte [PRINCIPLES.md](PRINCIPLES.md) para os 22 princípios canônicos aplicados.
- **AI Agent Briefing:** Instruções de operação para agentes autônomos em [AGENTS.md](AGENTS.md).
