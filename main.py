import core
from models import TaskOutput, CommitOutput

# Inicializa configurações e LLM
config = core.get_config_data()
llm = core.create_llm()


def run_task_translator():
    """Executa o Tradutor Técnico de Documentação."""
    print("\n" + "="*60)
    print("🔧 TRADUTOR TÉCNICO DE DOCUMENTAÇÃO")
    print("="*60)
    print("\nTransformo suas anotações informais em documentação formal.")
    print("Digite sua anotação de desenvolvimento:\n")
    
    user_input = input("> ")
    
    print("\n⏳ Processando...\n")
    
    crew = core.create_task_translator_crew(config, llm)
    result = crew.kickoff(inputs={'user_request': user_input})
    
    print("\n" + "="*60)
    print("📋 TASK GERADA")
    print("="*60)
    
    if hasattr(result, 'pydantic') and result.pydantic:
        task = result.pydantic
        
        tipo_emoji = {
            'feature': '✨', 'bugfix': '🐛', 'refactor': '♻️',
            'visual': '🎨', 'docs': '📝'
        }
        emoji = tipo_emoji.get(task.tipo, '📌')
        
        print(f"\n**Título:** {task.titulo}")
        print(f"\n**Tipo:** {emoji} {task.tipo}")
        print(f"\n**Descrição:**\n{task.descricao}")
        
        if task.arquivos_afetados:
            print(f"\n**Arquivos Afetados:**")
            for arquivo in task.arquivos_afetados:
                print(f"  - {arquivo}")
        
        if task.sugestao_divisao:
            print(f"\n⚠️ **Sugestão de Divisão:**\n   {task.sugestao_divisao}")
        
        # Salvar no histórico
        history_content = f"# Task: {task.titulo}\n\n**Tipo:** {task.tipo}\n\n## Descrição\n\n{task.descricao}\n"
        if task.arquivos_afetados:
            history_content += f"\n## Arquivos Afetados\n\n- " + "\n- ".join(task.arquivos_afetados) + "\n"
        saved_path = core.save_to_history(history_content, "task")
        print(f"\n💾 Salvo em: {saved_path}")
    else:
        print(result)


def run_commit_generator():
    """Executa o Gerador de Commits e PRs."""
    print("\n" + "="*60)
    print("🚀 GERADOR DE COMMITS E PULL REQUESTS")
    print("="*60)
    print("\nGero commits semânticos e PRs prontos para copiar.")
    print("\nDigite a descrição das suas mudanças:\n")
    
    user_input = input("> ")
    
    branch_name = input("\n📌 Nome da branch (opcional, pressione Enter para pular): ").strip()
    
    print("\n⏳ Processando...\n")
    
    crew = core.create_commit_generator_crew(config, llm)
    result = crew.kickoff(inputs={
        'user_request': user_input,
        'branch_name': branch_name if branch_name else "não informada"
    })
    
    print("\n" + "="*60)
    print("✅ COMMIT E PR GERADOS")
    print("="*60)
    
    if hasattr(result, 'pydantic') and result.pydantic:
        commit = result.pydantic
        
        tipo_emoji = {
            'feat': '✨', 'fix': '🐛', 'refactor': '♻️', 'style': '💅',
            'docs': '📝', 'test': '🧪', 'perf': '⚡', 'build': '🏗️',
            'chore': '🔧', 'ci': '🔄', 'cleanup': '🧹', 'remove': '🗑️'
        }
        emoji = tipo_emoji.get(commit.tipo, '📌')
        
        print(f"\n**Tipo:** {emoji} {commit.tipo}")
        print(f"\n**Título:** {commit.titulo}")
        
        print(f"\n**Detalhes:**")
        for detalhe in commit.detalhes:
            print(f"  - {detalhe}")
        
        print(f"\n" + "-"*60)
        print("📋 COMANDO GIT (copie e cole):")
        print("-"*60)
        print(f"\n{commit.comando_git}\n")
        
        print("-"*60)
        print("📝 PULL REQUEST:")
        print("-"*60)
        print(f"\n**Título:** {commit.pr_titulo}")
        print(f"\n**Descrição:**\n{commit.pr_descricao}")
        
        if commit.rastreabilidade:
            print(f"\n**Rastreabilidade:** {commit.rastreabilidade}")
        
        # Salvar no histórico
        history_content = f"# Commit: {commit.titulo}\n\n**Tipo:** {commit.tipo}\n\n## Comando Git\n\n```bash\n{commit.comando_git}\n```\n\n## Pull Request\n\n**Título:** {commit.pr_titulo}\n\n{commit.pr_descricao}\n"
        if commit.rastreabilidade:
            history_content += f"\n**Rastreabilidade:** {commit.rastreabilidade}\n"
        saved_path = core.save_to_history(history_content, "commit")
        print(f"\n💾 Salvo em: {saved_path}")
    else:
        print(result)


def run_pipeline():
    """Executa o Pipeline Completo: Tradutor → Gerador de Commits."""
    print("\n" + "="*60)
    print("🔄 PIPELINE COMPLETO")
    print("="*60)
    print("\nEsse modo executa os DOIS agentes em sequência:")
    print("  1️⃣  Tradutor → Gera task formal")
    print("  2️⃣  Gerador → Cria commit e PR")
    print("\nDigite sua anotação de desenvolvimento:\n")
    
    user_input = input("> ")
    branch_name = input("\n📌 Nome da branch (opcional): ").strip()
    
    # ========== FASE 1: Tradutor Técnico ==========
    print("\n" + "="*60)
    print("⏳ FASE 1: Gerando Task Formal...")
    print("="*60 + "\n")
    
    translator_crew = core.create_task_translator_crew(config, llm)
    task_result = translator_crew.kickoff(inputs={'user_request': user_input})
    
    task_output = None
    if hasattr(task_result, 'pydantic') and task_result.pydantic:
        task_output = task_result.pydantic
    
    # ========== FASE 2: Gerador de Commits ==========
    print("\n" + "="*60)
    print("⏳ FASE 2: Gerando Commit e PR...")
    print("="*60 + "\n")
    
    # Usar a task gerada como input para o gerador de commits
    if task_output:
        commit_input = f"Título: {task_output.titulo}\n\nDescrição: {task_output.descricao}"
    else:
        commit_input = user_input
    
    commit_crew = core.create_commit_generator_crew(config, llm)
    commit_result = commit_crew.kickoff(inputs={
        'user_request': commit_input,
        'branch_name': branch_name if branch_name else "não informada"
    })
    
    # ========== RESULTADO FINAL ==========
    print("\n" + "="*60)
    print("🎉 PIPELINE COMPLETO - RESULTADO FINAL")
    print("="*60)
    
    # Exibir Task
    print("\n" + "-"*60)
    print("📋 TASK GERADA:")
    print("-"*60)
    
    if task_output:
        tipo_emoji = {
            'feature': '✨', 'bugfix': '🐛', 'refactor': '♻️',
            'visual': '🎨', 'docs': '📝'
        }
        emoji = tipo_emoji.get(task_output.tipo, '📌')
        
        print(f"\n**Título:** {task_output.titulo}")
        print(f"**Tipo:** {emoji} {task_output.tipo}")
        print(f"\n**Descrição:**\n{task_output.descricao}")
        
        if task_output.arquivos_afetados:
            print(f"\n**Arquivos:** {', '.join(task_output.arquivos_afetados)}")
        
        if task_output.sugestao_divisao:
            print(f"\n⚠️ **Divisão sugerida:** {task_output.sugestao_divisao}")
    else:
        print(task_result)
    
    # Exibir Commit
    print("\n" + "-"*60)
    print("🚀 COMMIT E PR:")
    print("-"*60)
    
    if hasattr(commit_result, 'pydantic') and commit_result.pydantic:
        commit = commit_result.pydantic
        
        tipo_emoji = {
            'feat': '✨', 'fix': '🐛', 'refactor': '♻️', 'style': '💅',
            'docs': '📝', 'test': '🧪', 'perf': '⚡', 'build': '🏗️',
            'chore': '🔧', 'ci': '🔄', 'cleanup': '🧹', 'remove': '🗑️'
        }
        emoji = tipo_emoji.get(commit.tipo, '📌')
        
        print(f"\n**Tipo:** {emoji} {commit.tipo}")
        print(f"**Título:** {commit.titulo}")
        
        print(f"\n📋 COMANDO GIT:")
        print(f"\n{commit.comando_git}")
        
        print(f"\n📝 PR - Título: {commit.pr_titulo}")
        print(f"\n{commit.pr_descricao}")
        
        if commit.rastreabilidade:
            print(f"\n**Rastreabilidade:** {commit.rastreabilidade}")
            
        # Salvar Pipeline no histórico
        history_content = "# Pipeline Completo\n\n"
        if task_output:
            history_content += f"## Task\n\n**Título:** {task_output.titulo}\n\n**Tipo:** {task_output.tipo}\n\n{task_output.descricao}\n\n"
        if hasattr(commit_result, 'pydantic') and commit_result.pydantic:
            commit = commit_result.pydantic
            history_content += f"## Commit\n\n**Tipo:** {commit.tipo}\n\n**Título:** {commit.titulo}\n\n```bash\n{commit.comando_git}\n```\n\n## Pull Request\n\n**Título:** {commit.pr_titulo}\n\n{commit.pr_descricao}\n"
            if commit.rastreabilidade:
                history_content += f"\n**Rastreabilidade:** {commit.rastreabilidade}\n"
        saved_path = core.save_to_history(history_content, "pipeline")
        print(f"\n💾 Salvo em: {saved_path}")
    else:
        print(commit_result)
    
    print("\n" + "="*60 + "\n")


def main():
    """Menu principal do sistema."""
    while True:
        print("\n" + "="*60)
        print("🤖 ASSISTENTE DE DESENVOLVIMENTO COTIN")
        print("="*60)
        print("\nEscolha uma opção:\n")
        print("  1️⃣  Tradutor Técnico (anotações → documentação formal)")
        print("  2️⃣  Gerador de Commits/PRs (mudanças → git commit)")
        print("  3️⃣  Pipeline Completo (anotação → task + commit)")
        print("  0️⃣  Sair\n")
        
        choice = input("Opção: ").strip()
        
        if choice == "1":
            run_task_translator()
        elif choice == "2":
            run_commit_generator()
        elif choice == "3":
            run_pipeline()
        elif choice == "0":
            print("\n👋 Até logo!\n")
            break
        else:
            print("\n❌ Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()
