import streamlit as st
import os
import core

# CSS customizado para tema escuro moderno
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    }
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
    }
    .result-box {
        background: rgba(255,255,255,0.05);
        border-radius: 10px;
        padding: 20px;
        border: 1px solid rgba(255,255,255,0.1);
        margin: 10px 0;
    }
    .copy-box {
        background: #1e1e1e;
        border-radius: 8px;
        padding: 15px;
        font-family: 'Consolas', monospace;
        border: 1px solid #3d3d3d;
    }
    .success-badge {
        background: linear-gradient(90deg, #11998e, #38ef7d);
        color: white;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_config():
    """Wrapper com cache para carregar configurações."""
    return core.get_config_data()


@st.cache_resource
def get_llm():
    """Wrapper com cache para criar LLM."""
    return core.create_llm()


def main():
    # Header
    st.markdown('<h1 class="main-header">🤖 Assistente de Desenvolvimento COTIN</h1>', unsafe_allow_html=True)
    
    # Carregar configurações
    config = load_config()
    llm = get_llm()
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configurações")
        
        mode = st.radio(
            "Escolha o modo:",
            ["🔧 Tradutor Técnico", "🚀 Gerador de Commits", "🔄 Pipeline Completo"],
            index=2
        )
        
        st.divider()
        
        st.markdown("### 📚 Base de Conhecimento")
        uploaded_file = st.file_uploader("Atualizar Regras (PDF)", type="pdf")
        if uploaded_file is not None:
            if st.button("📤 Atualizar PDF"):
                with st.spinner("Atualizando..."):
                    msg = core.update_knowledge_base(uploaded_file)
                st.success(msg)
        
        st.divider()
        
        st.markdown("### 🕵️ Controle de Qualidade")
        use_reviewer = st.checkbox("Ativar Agente Revisor", value=True, help="O agente revisor verifica se o output segue 100% das regras.")
        
        st.divider()
        
        st.markdown("### 📌 Branch (opcional)")
        branch_name = st.text_input("Nome da branch", placeholder="pbi_12345/task_67890")
        
        st.divider()
        st.markdown("### ℹ️ Sobre")
        st.markdown("""
        - **Tradutor**: Anotações → Docs formais
        - **Commits**: Mudanças → Git commit
        - **Pipeline**: Executa ambos
        """)
    
    # Abas principais
    tab1, tab2 = st.tabs(["🛠️ Gerador", "📜 Histórico"])
    
    # ==================== ABA 1: GERADOR ====================
    with tab1:
        st.markdown("### ✏️ Digite sua anotação de desenvolvimento")
        user_input = st.text_area(
            "Anotação",
            placeholder="Ex: Arrumei o botão vazando no mobile, mudei padding e tirei console.log",
            height=120,
            label_visibility="collapsed"
        )
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            process_btn = st.button("🚀 Processar", type="primary", use_container_width=True)
        
        if process_btn and user_input:
            
            # ==================== TRADUTOR ====================
            if mode == "🔧 Tradutor Técnico":
                with st.spinner("⏳ Gerando task formal..."):
                    crew = core.create_task_translator_crew(config, llm)
                    result = crew.kickoff(inputs={'user_request': user_input})
                
                if hasattr(result, 'pydantic') and result.pydantic:
                    task = result.pydantic
                    
                    # --- REVISOR ---
                    if use_reviewer:
                        with st.spinner("🕵️ Agente Revisor analisando qualidade..."):
                            reviewer_crew = core.create_reviewer_crew(config, llm, core.TaskOutput)
                            review_result = reviewer_crew.kickoff(inputs={
                                'content_type': 'Task',
                                'original_content': task.model_dump_json(indent=2)
                            })
                            if hasattr(review_result, 'pydantic') and review_result.pydantic:
                                task = review_result.pydantic
                                st.info("✅ Conteúdo aprovado pelo Revisor!")
                    # ---------------
                    
                    st.success("✅ Task gerada com sucesso!")
                    
                    tipo_emoji = {'feature': '✨', 'bugfix': '🐛', 'refactor': '♻️', 'visual': '🎨', 'docs': '📝'}
                    emoji = tipo_emoji.get(task.tipo, '📌')
                    
                    st.markdown(f"### 📋 {task.titulo}")
                    st.markdown(f"**Tipo:** {emoji} {task.tipo}")
                    st.markdown(f"**Descrição:**\n\n{task.descricao}")
                    
                    if task.arquivos_afetados:
                        st.markdown(f"**Arquivos:** {', '.join(task.arquivos_afetados)}")
                    
                    if task.sugestao_divisao:
                        st.warning(f"⚠️ **Sugestão de divisão:** {task.sugestao_divisao}")
                    
                    # Salvar no histórico
                    history_content = f"# Task: {task.titulo}\n\n**Tipo:** {task.tipo}\n\n## Descrição\n\n{task.descricao}\n"
                    if task.arquivos_afetados:
                        history_content += f"\n## Arquivos Afetados\n\n- " + "\n- ".join(task.arquivos_afetados) + "\n"
                    saved_path = core.save_to_history(history_content, "task")
                    st.caption(f"💾 Salvo em: {saved_path}")
            
            # ==================== COMMITS ====================
            elif mode == "🚀 Gerador de Commits":
                with st.spinner("⏳ Gerando commit e PR..."):
                    crew = core.create_commit_generator_crew(config, llm)
                    result = crew.kickoff(inputs={
                        'user_request': user_input,
                        'branch_name': branch_name if branch_name else "não informada"
                    })
                
                if hasattr(result, 'pydantic') and result.pydantic:
                    commit = result.pydantic

                    # --- REVISOR ---
                    if use_reviewer:
                        with st.spinner("🕵️ Agente Revisor analisando qualidade..."):
                            reviewer_crew = core.create_reviewer_crew(config, llm, core.CommitOutput)
                            review_result = reviewer_crew.kickoff(inputs={
                                'content_type': 'Commit',
                                'original_content': commit.model_dump_json(indent=2)
                            })
                            if hasattr(review_result, 'pydantic') and review_result.pydantic:
                                commit = review_result.pydantic
                                st.info("✅ Conteúdo aprovado pelo Revisor!")
                    # ---------------
                    
                    st.success("✅ Commit e PR gerados!")
                    
                    tipo_emoji = {'feat': '✨', 'fix': '🐛', 'refactor': '♻️', 'style': '💅', 'docs': '📝', 
                                 'test': '🧪', 'perf': '⚡', 'build': '🏗️', 'chore': '🔧', 'ci': '🔄', 
                                 'cleanup': '🧹', 'remove': '🗑️'}
                    emoji = tipo_emoji.get(commit.tipo, '📌')
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("### 📋 Commit")
                        st.markdown(f"**Tipo:** {emoji} {commit.tipo}")
                        st.markdown(f"**Título:** {commit.titulo}")
                        
                        st.markdown("**Comando Git:**")
                        st.code(commit.comando_git, language="bash")
                    
                    with col2:
                        st.markdown("### 📝 Pull Request")
                        st.markdown(f"**Título:** {commit.pr_titulo}")
                        st.markdown(f"**Descrição:**\n\n{commit.pr_descricao}")
                        
                        if commit.rastreabilidade:
                            st.info(f"🔗 **Rastreabilidade:** {commit.rastreabilidade}")
                    
                    # Salvar no histórico
                    history_content = f"# Commit: {commit.titulo}\n\n**Tipo:** {commit.tipo}\n\n## Comando Git\n\n```bash\n{commit.comando_git}\n```\n\n## Pull Request\n\n**Título:** {commit.pr_titulo}\n\n{commit.pr_descricao}\n"
                    if commit.rastreabilidade:
                        history_content += f"\n**Rastreabilidade:** {commit.rastreabilidade}\n"
                    saved_path = core.save_to_history(history_content, "commit")
                    st.caption(f"💾 Salvo em: {saved_path}")
            
            # ==================== PIPELINE ====================
            elif mode == "🔄 Pipeline Completo":
                
                # Fase 1
                with st.spinner("⏳ Fase 1: Gerando task formal..."):
                    translator_crew = core.create_task_translator_crew(config, llm)
                    task_result = translator_crew.kickoff(inputs={'user_request': user_input})
                
                task_output = None
                if hasattr(task_result, 'pydantic') and task_result.pydantic:
                    task_output = task_result.pydantic
                    
                    # --- REVISOR (Task) ---
                    if use_reviewer:
                        with st.spinner("🕵️ Agente Revisor analisando Task..."):
                            reviewer_crew = core.create_reviewer_crew(config, llm, core.TaskOutput)
                            review_result = reviewer_crew.kickoff(inputs={
                                'content_type': 'Task',
                                'original_content': task_output.model_dump_json(indent=2)
                            })
                            if hasattr(review_result, 'pydantic') and review_result.pydantic:
                                task_output = review_result.pydantic
                    # ----------------------
                
                # Fase 2
                with st.spinner("⏳ Fase 2: Gerando commit e PR..."):
                    commit_input = f"Título: {task_output.titulo}\n\nDescrição: {task_output.descricao}" if task_output else user_input
                    commit_crew = core.create_commit_generator_crew(config, llm)
                    commit_result = commit_crew.kickoff(inputs={
                        'user_request': commit_input,
                        'branch_name': branch_name if branch_name else "não informada"
                    })
                
                st.success("✅ Pipeline completo!")
                
                # Resultados
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### 📋 Task Gerada")
                    if task_output:
                        tipo_emoji = {'feature': '✨', 'bugfix': '🐛', 'refactor': '♻️', 'visual': '🎨', 'docs': '📝'}
                        emoji = tipo_emoji.get(task_output.tipo, '📌')
                        
                        st.markdown(f"**Título:** {task_output.titulo}")
                        st.markdown(f"**Tipo:** {emoji} {task_output.tipo}")
                        st.markdown(f"**Descrição:**\n\n{task_output.descricao}")
                        
                        if task_output.sugestao_divisao:
                            st.warning(f"⚠️ {task_output.sugestao_divisao}")
                
                with col2:
                    st.markdown("### 🚀 Commit e PR")
                    if hasattr(commit_result, 'pydantic') and commit_result.pydantic:
                        commit = commit_result.pydantic

                        # --- REVISOR (Commit) ---
                        if use_reviewer:
                            with st.spinner("🕵️ Agente Revisor analisando Commit..."):
                                reviewer_crew = core.create_reviewer_crew(config, llm, core.CommitOutput)
                                review_result = reviewer_crew.kickoff(inputs={
                                    'content_type': 'Commit',
                                    'original_content': commit.model_dump_json(indent=2)
                                })
                                if hasattr(review_result, 'pydantic') and review_result.pydantic:
                                    commit = review_result.pydantic
                                    st.info("Commit aprovado pelo Revisor!")
                        # ------------------------
                        
                        tipo_emoji = {'feat': '✨', 'fix': '🐛', 'refactor': '♻️', 'style': '💅', 'docs': '📝',
                                     'test': '🧪', 'perf': '⚡', 'build': '🏗️', 'chore': '🔧', 'ci': '🔄',
                                     'cleanup': '🧹', 'remove': '🗑️'}
                        emoji = tipo_emoji.get(commit.tipo, '📌')
                        
                        st.markdown(f"**Tipo:** {emoji} {commit.tipo}")
                        st.markdown(f"**Título:** {commit.titulo}")
                        
                        st.markdown("**Comando Git:**")
                        st.code(commit.comando_git, language="bash")
                        
                        st.markdown(f"**PR:** {commit.pr_titulo}")
                        
                        if commit.rastreabilidade:
                            st.info(f"🔗 {commit.rastreabilidade}")
                
                # Salvar pipeline completo no histórico
                history_content = "# Pipeline Completo\n\n"
                if task_output:
                    history_content += f"## Task\n\n**Título:** {task_output.titulo}\n\n**Tipo:** {task_output.tipo}\n\n{task_output.descricao}\n\n"
                # A variável commit aqui pode estar desatualizada se não tiver sido definida ou atualizada pelo revisor no escopo correto.
                # Corrigindo para usar a variável 'commit' localmente se disponível.
                # No bloco do pipeline, 'commit' foi definida dentro do 'if hasattr'. 
                # Preciso garantir que ela esteja acessível ou que eu use a referência correta.
                # Vou simplificar: se 'commit' foi definida (pelo gerador ou revisor), usá-la.
                
                # O bloco anterior tem 'if hasattr(commit_result...): commit = ...'
                # O revisor atualiza 'commit'
                # Mas 'commit' só existe dentro do 'if'.
                # Vou ajustar a lógica de salvamento para verificar a existência de 'commit'.
                
                # Na verdade, a variável 'commit' não está definida no escopo externo do 'if hasattr'.
                # O código original já tinha esse problema potencial ou eu introduzi?
                # O código original acessava 'commit_result.pydantic' para salvar.
                # Eu devo usar a variável 'commit' atualizada se ela existir.
                
                final_commit_obj = None
                if 'commit' in locals():
                     final_commit_obj = commit
                elif hasattr(commit_result, 'pydantic') and commit_result.pydantic:
                     final_commit_obj = commit_result.pydantic

                if final_commit_obj:
                    history_content += f"## Commit\n\n**Tipo:** {final_commit_obj.tipo}\n\n**Título:** {final_commit_obj.titulo}\n\n```bash\n{final_commit_obj.comando_git}\n```\n\n## Pull Request\n\n**Título:** {final_commit_obj.pr_titulo}\n\n{final_commit_obj.pr_descricao}\n"
                    if final_commit_obj.rastreabilidade:
                        history_content += f"\n**Rastreabilidade:** {final_commit_obj.rastreabilidade}\n"
                saved_path = core.save_to_history(history_content, "pipeline")
                st.caption(f"💾 Salvo em: {saved_path}")
        
        elif process_btn and not user_input:
            st.warning("⚠️ Por favor, digite uma anotação para processar.")
            
    # ==================== ABA 2: HISTÓRICO ====================
    with tab2:
        st.markdown("### 📜 Histórico de Gerações")
        
        files = core.get_history_list()
        
        if not files:
            st.info("Nenhum histórico encontrado ainda.")
        else:
            col_list, col_view = st.columns([1, 2])
            
            with col_list:
                st.caption("Selecione um item:")
                selected_file = st.radio(
                    "Arquivos", 
                    files, 
                    index=0,
                    label_visibility="collapsed"
                )
            
            with col_view:
                if selected_file:
                    content = core.read_history_item(selected_file)
                    st.markdown(f'<div class="copy-box">{content}</div>', unsafe_allow_html=True)
                    st.download_button(
                        label="📥 Baixar Markdown",
                        data=content,
                        file_name=selected_file,
                        mime="text/markdown"
                    )


if __name__ == "__main__":
    main()