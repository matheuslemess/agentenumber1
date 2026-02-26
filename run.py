"""
run.py — Ponto de entrada do Assistente de Desenvolvimento.
Pergunta ao usuário se quer rodar via CLI (terminal) ou via Streamlit (navegador).
"""

import os
import sys
import subprocess

# ─────────────────────────────────────────────
# Cores ANSI
# ─────────────────────────────────────────────
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RED    = "\033[91m"
RESET  = "\033[0m"


def c(text, color):
    return f"{color}{text}{RESET}"


def print_banner():
    os.system("")  # Habilita cores ANSI no Windows
    print()
    print(c("  ╔══════════════════════════════════════════════╗", CYAN))
    print(c("  ║     🤖  ASSISTENTE DE DESENVOLVIMENTO        ║", BOLD + CYAN))
    print(c("  ╚══════════════════════════════════════════════╝", CYAN))
    print()
    print(f"  Como você quer iniciar?\n")
    print(f"   {c('1', BOLD + CYAN)}  {c('Terminal (CLI)', BOLD)}  {c('— roda direto aqui no CMD', DIM)}")
    print(f"   {c('2', BOLD + CYAN)}  {c('Navegador (Streamlit)', BOLD)}  {c('— abre interface visual no browser', DIM)}")
    print(f"   {c('0', BOLD + RED)}  Sair")
    print()


def run_cli():
    """Executa a CLI diretamente neste processo."""
    import main as cli_main
    cli_main.main()


def run_streamlit():
    """Inicia o servidor Streamlit em um subprocesso."""
    python = sys.executable
    app_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py")

    print(f"\n  {c('⏳ Abrindo o Streamlit no navegador...', YELLOW)}")
    print(f"  {c('Para encerrar, pressione Ctrl+C aqui no terminal.', DIM)}\n")

    try:
        subprocess.run(
            [python, "-m", "streamlit", "run", app_path],
            check=True
        )
    except KeyboardInterrupt:
        print(f"\n  {c('Streamlit encerrado.', YELLOW)}\n")
    except FileNotFoundError:
        print(f"\n  {c('Erro: Streamlit não encontrado.', RED)}")
        print(f"  {c('Instale com: pip install streamlit', DIM)}\n")
    except subprocess.CalledProcessError as e:
        print(f"\n  {c(f'Erro ao iniciar o Streamlit: {e}', RED)}\n")


def main():
    print_banner()

    choice = input(f"  {c('Opção:', CYAN)} ").strip()

    if choice == "1":
        run_cli()
    elif choice == "2":
        run_streamlit()
    elif choice == "0":
        print(f"\n  {c('👋 Até logo!', BOLD)}\n")
    else:
        print(f"\n  {c('Opção inválida.', RED)} Rode novamente e escolha 1 ou 2.\n")


if __name__ == "__main__":
    main()
