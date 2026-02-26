import os
import time
import re
import core
from models import TaskOutput, CommitOutput

# ─────────────────────────────────────────────
# Cores ANSI para terminal
# ─────────────────────────────────────────────
GREEN   = "\033[92m"
YELLOW  = "\033[93m"
RED     = "\033[91m"
CYAN    = "\033[96m"
BOLD    = "\033[1m"
DIM     = "\033[2m"
RESET   = "\033[0m"

def c(text, color):
    return f"{color}{text}{RESET}"

def header(title):
    line = "═" * 60
    print(f"\n{c(line, CYAN)}")
    print(f"{c(f'  {title}', BOLD + CYAN)}")
    print(f"{c(line, CYAN)}")

def divider():
    print(f"{c('─' * 60, DIM)}")

def ok(msg):   print(f"  {c('✔', GREEN)}  {msg}")
def warn(msg): print(f"  {c('⚠', YELLOW)}  {c(msg, YELLOW)}")
def err(msg):  print(f"  {c('✖', RED)}  {c(msg, RED)}")
def info(msg): print(f"  {c('ℹ', CYAN)}  {msg}")

def multiline_input(prompt_color=GREEN):
    """Lê múltiplas linhas até o usuário pressionar Enter duas vezes (linha vazia).
    Suporta colar texto com quebras de linha sem vazar para o menu."""
    print(f"  {c('(pressione Enter duas vezes para confirmar)', DIM)}")
    lines = []
    while True:
        try:
            line = input(f"  {c('│', prompt_color)} ")
        except EOFError:
            break
        if line == "" and lines and lines[-1] == "":
            # Duas linhas vazias seguidas = fim da entrada
            # Remove a última linha vazia que serviu como sentinel
            lines.pop()
            break
        lines.append(line)
    return "\n".join(lines).strip()

# ─────────────────────────────────────────────
# Fallback de modelos (igual ao app.py)
# ─────────────────────────────────────────────
def execute_with_fallback(crew_func, config, inputs):
    """Executa crew com fallback automático de modelos em caso de erro de cota."""
    while True:
        try:
            llm = core.create_llm()
            crew = crew_func(config, llm)
            return crew.kickoff(inputs=inputs)
        except Exception as e:
            error_str = str(e)

            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "quota" in error_str.lower():
                if core.switch_to_next_model():
                    new_model = core.get_current_model()
                    warn(f"Quota esgotada! Trocando para: {c(new_model, BOLD)}")
                    time.sleep(2)
                    continue
                else:
                    wait_time = 20.0
                    try:
                        match = re.search(r"retry in (\d+(\.\d+)?)s", error_str)
                        if match:
                            wait_time = float(match.group(1)) + 2.0
                    except:
                        pass
                    warn(f"Todos os modelos sem cota. Aguardando {wait_time:.1f}s...")
                    time.sleep(wait_time)
                    core.reset_model()
                    info("Tentando novamente com o modelo principal...")
                    continue

            raise


# ─────────────────────────────────────────────
# Helpers de exibição
# ─────────────────────────────────────────────
TIPO_EMOJI_TASK = {
    'feature': '✨', 'bugfix': '🐛', 'refactor': '♻️',
    'visual': '🎨', 'docs': '📝'
}
TIPO_EMOJI_COMMIT = {
    'feat': '✨', 'fix': '🐛', 'refactor': '♻️', 'style': '💅',
    'docs': '📝', 'test': '🧪', 'perf': '⚡', 'build': '🏗️',
    'chore': '🔧', 'ci': '🔄', 'cleanup': '🧹', 'remove': '🗑️'
}

def show_task(task):
    emoji = TIPO_EMOJI_TASK.get(task.tipo, '📌')
    print(f"\n  {c('Tipo:', BOLD)}   {emoji} {task.tipo}")
    print(f"  {c('Título:', BOLD)} {c(task.titulo, CYAN)}")
    print(f"\n  {c('Descrição:', BOLD)}")
    for linha in task.descricao.splitlines():
        print(f"    {linha}")
    if task.arquivos_afetados:
        print(f"\n  {c('Arquivos afetados:', BOLD)}")
        for arq in task.arquivos_afetados:
            print(f"    {c('•', GREEN)} {arq}")
    if task.sugestao_divisao:
        warn(f"Sugestão de divisão: {task.sugestao_divisao}")

def show_commit(commit):
    emoji = TIPO_EMOJI_COMMIT.get(commit.tipo, '📌')
    print(f"\n  {c('Tipo:', BOLD)}   {emoji} {commit.tipo}")
    print(f"  {c('Título:', BOLD)} {c(commit.titulo, CYAN)}")

    if commit.detalhes:
        print(f"\n  {c('Detalhes:', BOLD)}")
        for d in commit.detalhes:
            print(f"    {c('•', GREEN)} {d}")

    print(f"\n  {c('Comando Git (copie e cole):', BOLD)}")
    divider()
    print(f"  {c(commit.comando_git, BOLD + GREEN)}")
    divider()

    print(f"\n  {c('Pull Request:', BOLD)}")
    print(f"  {c('Título:', BOLD)} {commit.pr_titulo}")
    print(f"\n  {c('Descrição:', BOLD)}")
    for linha in commit.pr_descricao.splitlines():
        print(f"    {linha}")

    if commit.rastreabilidade:
        info(f"Rastreabilidade: {commit.rastreabilidade}")


# ─────────────────────────────────────────────
# Modos
# ─────────────────────────────────────────────
def ask_reviewer():
    resp = input(f"\n  {c('Ativar agente revisor? (s/n, padrão: s):', CYAN)} ").strip().lower()
    return resp != 'n'

def run_task_translator(config, use_reviewer):
    header("🔧 TRADUTOR TÉCNICO DE DOCUMENTAÇÃO")
    print(f"\n  {DIM}Transformo suas anotações informais em documentação formal.{RESET}")
    print(f"\n  Digite sua anotação de desenvolvimento:\n")

    user_input = multiline_input()
    if not user_input:
        err("Nenhuma entrada fornecida.")
        return

    print(f"\n  {c('⏳ Gerando task...', YELLOW)}\n")

    result = execute_with_fallback(
        core.create_task_translator_crew,
        config,
        {'user_request': user_input}
    )

    if not (hasattr(result, 'pydantic') and result.pydantic):
        err("Falha ao gerar task.")
        print(result)
        return

    task = result.pydantic

    if use_reviewer:
        print(f"\n  {c('⏳ Revisando qualidade...', YELLOW)}\n")
        reviewer_func = lambda c_, l: core.create_reviewer_crew(c_, l, TaskOutput)
        review = execute_with_fallback(
            reviewer_func,
            config,
            {'content_type': 'Task', 'original_content': task.model_dump_json(indent=2)}
        )
        if hasattr(review, 'pydantic') and review.pydantic:
            task = review.pydantic

    header("📋 TASK GERADA")
    show_task(task)
    print()
    ok("Concluído!")

def run_commit_generator(config, use_reviewer):
    header("🚀 GERADOR DE COMMITS E PULL REQUESTS")
    print(f"\n  {DIM}Gero commits semânticos e PRs prontos para copiar.{RESET}")
    print(f"\n  Digite a descrição das suas mudanças:\n")

    user_input = multiline_input()
    if not user_input:
        err("Nenhuma entrada fornecida.")
        return

    branch_name = input(f"\n  {c('📌 Nome da branch (opcional, Enter para pular):', CYAN)} ").strip()

    print(f"\n  {c('⏳ Gerando commit e PR...', YELLOW)}\n")

    result = execute_with_fallback(
        core.create_commit_generator_crew,
        config,
        {
            'user_request': user_input,
            'branch_name': branch_name if branch_name else "não informada"
        }
    )

    if not (hasattr(result, 'pydantic') and result.pydantic):
        err("Falha ao gerar commit.")
        print(result)
        return

    commit = result.pydantic

    if use_reviewer:
        print(f"\n  {c('⏳ Revisando qualidade...', YELLOW)}\n")
        reviewer_func = lambda c_, l: core.create_reviewer_crew(c_, l, CommitOutput)
        review = execute_with_fallback(
            reviewer_func,
            config,
            {'content_type': 'Commit', 'original_content': commit.model_dump_json(indent=2)}
        )
        if hasattr(review, 'pydantic') and review.pydantic:
            commit = review.pydantic

    header("✅ COMMIT E PR GERADOS")
    show_commit(commit)
    print()
    ok("Concluído!")

def run_pipeline(config, use_reviewer):
    header("🔄 PIPELINE COMPLETO")
    print(f"\n  {DIM}Executa os DOIS agentes em sequência: Tradutor → Gerador de Commits.{RESET}")
    print(f"\n  Digite sua anotação de desenvolvimento:\n")

    user_input = multiline_input()
    if not user_input:
        err("Nenhuma entrada fornecida.")
        return

    branch_name = input(f"\n  {c('📌 Nome da branch (opcional, Enter para pular):', CYAN)} ").strip()

    # ── Fase 1: Tradutor ──────────────────────────────────
    print(f"\n  {c('⏳ [1/4] Gerando task formal...', YELLOW)}\n")
    task_result = execute_with_fallback(
        core.create_task_translator_crew,
        config,
        {'user_request': user_input}
    )

    task_output = None
    if hasattr(task_result, 'pydantic') and task_result.pydantic:
        task_output = task_result.pydantic

        # ── Fase 2: Revisor de Task ───────────────────────
        if use_reviewer and task_output:
            print(f"\n  {c('⏳ [2/4] Revisando task...', YELLOW)}\n")
            reviewer_func = lambda c_, l: core.create_reviewer_crew(c_, l, TaskOutput)
            review = execute_with_fallback(
                reviewer_func,
                config,
                {'content_type': 'Task', 'original_content': task_output.model_dump_json(indent=2)}
            )
            if hasattr(review, 'pydantic') and review.pydantic:
                task_output = review.pydantic

    # ── Fase 3: Gerador de Commits ────────────────────────
    commit_input = (
        f"Título: {task_output.titulo}\n\nDescrição: {task_output.descricao}"
        if task_output else user_input
    )

    print(f"\n  {c('⏳ [3/4] Gerando commit e PR...', YELLOW)}\n")
    commit_result = execute_with_fallback(
        core.create_commit_generator_crew,
        config,
        {
            'user_request': commit_input,
            'branch_name': branch_name if branch_name else "não informada"
        }
    )

    commit_output = None
    if hasattr(commit_result, 'pydantic') and commit_result.pydantic:
        commit_output = commit_result.pydantic

        # ── Fase 4: Revisor de Commit ─────────────────────
        if use_reviewer and commit_output:
            print(f"\n  {c('⏳ [4/4] Revisando commit...', YELLOW)}\n")
            reviewer_func = lambda c_, l: core.create_reviewer_crew(c_, l, CommitOutput)
            review = execute_with_fallback(
                reviewer_func,
                config,
                {'content_type': 'Commit', 'original_content': commit_output.model_dump_json(indent=2)}
            )
            if hasattr(review, 'pydantic') and review.pydantic:
                commit_output = review.pydantic

    # ── Resultado Final ────────────────────────────────────
    header("🎉 PIPELINE COMPLETO — RESULTADO FINAL")

    print(f"\n{c('─' * 60, DIM)}")
    print(f"  {c('📋 TASK GERADA', BOLD)}")
    print(f"{c('─' * 60, DIM)}")
    if task_output:
        show_task(task_output)
    else:
        err("Não foi possível gerar a task.")

    print(f"\n{c('─' * 60, DIM)}")
    print(f"  {c('🚀 COMMIT E PR', BOLD)}")
    print(f"{c('─' * 60, DIM)}")
    if commit_output:
        show_commit(commit_output)
    else:
        err("Não foi possível gerar o commit.")

    print()
    ok("Pipeline concluído!")


# ─────────────────────────────────────────────
# Menu principal
# ─────────────────────────────────────────────
def main():
    # Habilitar cores ANSI no Windows
    os.system("")

    config = core.get_config_data()

    while True:
        header("🤖 ASSISTENTE DE DESENVOLVIMENTO — CLI")
        print(f"\n  {c('Modelo atual:', DIM)} {c(core.get_current_model(), CYAN)}")
        print(f"\n  Escolha uma opção:\n")
        print(f"   {c('1', BOLD+CYAN)}  Tradutor Técnico  {DIM}(anotações → documentação formal){RESET}")
        print(f"   {c('2', BOLD+CYAN)}  Gerador de Commits/PRs  {DIM}(mudanças → git commit){RESET}")
        print(f"   {c('3', BOLD+CYAN)}  Pipeline Completo  {DIM}(anotação → task + commit){RESET}")
        print(f"   {c('0', BOLD+RED)}  Sair\n")

        choice = input(f"  {c('Opção:', CYAN)} ").strip()

        if choice == "0":
            print(f"\n  {c('👋 Até logo!', BOLD)}\n")
            break

        if choice not in ("1", "2", "3"):
            err("Opção inválida. Tente novamente.")
            continue

        use_reviewer = ask_reviewer()

        if choice == "1":
            run_task_translator(config, use_reviewer)
        elif choice == "2":
            run_commit_generator(config, use_reviewer)
        elif choice == "3":
            run_pipeline(config, use_reviewer)

        input(f"\n  {c('Pressione Enter para voltar ao menu...', DIM)}")


if __name__ == "__main__":
    main()
