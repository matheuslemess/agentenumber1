import streamlit as st
import os
import core

# CSS customizado - COTIN CYBER THEME
# CSS customizado - COTIN CYBER THEME (SAFE MODE)
st.markdown("""
</style>
<style>
    /* ========== FALLOUT PIP-BOY THEME (POLISHED) ========== */
    
    /* 1. IMPORTS & VARIABLES */
    @import url('https://fonts.googleapis.com/css2?family=VT323&family=Share+Tech+Mono&display=swap');
    
    :root {
        --pip-green: #14f914;
        --pip-green-dim: #0c8f0c;
        --pip-bg: #0a0c0a;
        --pip-overlay: rgba(20, 249, 20, 0.03);
    }
    
    /* 2. BASE STYLES */
    html, body, .stApp {
        background-color: var(--pip-bg) !important;
        font-family: 'VT323', monospace !important;
        color: var(--pip-green) !important;
    }
    
    h1, h2, h3, h4, h5, h6, .stMarkdown, p, label {
        color: var(--pip-green) !important;
        font-family: 'VT323', monospace !important;
        text-shadow: 0 0 2px var(--pip-green-dim);
    }
    
    /* 3. SAFE SCANLINE OVERLAY */
    /* Use pointer-events: none to ensure clicks pass through */
    .stApp::before {
        content: " ";
        display: block;
        position: absolute;
        top: 0;
        left: 0;
        bottom: 0;
        right: 0;
        background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.1) 50%), 
                    linear-gradient(90deg, rgba(255, 0, 0, 0.03), rgba(0, 255, 0, 0.01), rgba(0, 0, 255, 0.03));
        z-index: 9999;
        background-size: 100% 2px, 3px 100%;
        pointer-events: none; /* CRITICAL FIX */
    }
    

    /* 4. CONTAINER STYLING */
    .block-container {
        border: 2px solid var(--pip-green);
        border-radius: 15px;
        background: rgba(10, 12, 10, 0.8);
        box-shadow: 0 0 15px var(--pip-green-dim);
        padding: 1rem 2rem !important;
        margin-top: 1rem;
        max-width: 95vw !important; /* Force full width */
        width: 100% !important;
    }
    
    @media (min-width: 1200px) {
        .block-container {
            max-width: 95vw !important; /* Override Streamlit default centering */
        }
    }

    /* 5. INPUTS & WIDGETS */
    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
        background-color: #000 !important;
        color: var(--pip-green) !important;
        border: 1px solid var(--pip-green) !important;
        font-family: 'Share Tech Mono', monospace !important;
        border-radius: 0 !important;
        font-size: 1.1rem;
    }
    
    /* 6. BUTTONS */
    .stButton button {
        background-color: #000 !important;
        color: var(--pip-green) !important;
        border: 2px solid var(--pip-green) !important;
        font-family: 'Share Tech Mono', monospace !important;
        text-transform: uppercase;
        letter-spacing: 2px;
        transition: all 0.3s ease;
        width: 100%; /* Full width buttons */
    }
    .stButton button:hover {
        background-color: var(--pip-green) !important;
        color: #000 !important;
        box-shadow: 0 0 15px var(--pip-green);
    }
    
    /* 7. SIDEBAR */
    section[data-testid="stSidebar"] {
        background-color: #050505 !important;
        border-right: 2px solid var(--pip-green-dim);
    }
    
    /* 8. LOADING OVERLAY */
    .fullscreen-loading-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        background-color: rgba(0, 0, 0, 0.95) !important;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 100000; /* High z-index to sit on top of everything */
        backdrop-filter: blur(5px);
    }
    .loading-content {
        text-align: center;
        background: rgba(0, 0, 0, 0.8);
        padding: 2rem;
        border: 2px solid var(--pip-green);
        border-radius: 20px;
        box-shadow: 0 0 50px rgba(20, 249, 20, 0.2);
    }
    .walking-gif, .success-character {
        filter: drop-shadow(0 0 15px var(--pip-green));
        margin-bottom: 20px;
        width: 180px;
        height: auto;
    }
    .success-character-clickable {
        cursor: pointer;
        transition: all 0.2s ease;
        filter: drop-shadow(0 0 15px var(--pip-green));
        margin-bottom: 20px;
        width: 180px;
        height: auto;
    }
    .success-character-clickable:hover {
        transform: scale(1.05);
        filter: drop-shadow(0 0 25px var(--pip-green));
    }
    .click-hint {
        font-family: 'VT323', monospace;
        color: var(--pip-green);
        font-size: 1rem;
        opacity: 0.7;
        margin-top: 10px;
        animation: blink-hint 1.5s infinite;
    }
    @keyframes blink-hint {
        0%, 100% { opacity: 0.7; }
        50% { opacity: 0.3; }
    }
    /* FALLOUT STYLE PROGRESS BAR */
    .fallout-progress-bar {
        width: 200px;
        height: 20px;
        border: 2px solid var(--pip-green);
        box-shadow: 0 0 10px var(--pip-green-dim), inset 0 0 5px rgba(20, 249, 20, 0.1);
        background: #000;
        display: flex;
        gap: 3px;
        padding: 3px;
        margin-top: 15px;
    }
    .fallout-progress-segment {
        flex: 1;
        height: 100%;
        background: var(--pip-green);
        box-shadow: 0 0 5px var(--pip-green);
        animation: segment-pulse 1s infinite;
    }
    .fallout-progress-segment:nth-child(1) { animation-delay: 0s; }
    .fallout-progress-segment:nth-child(2) { animation-delay: 0.1s; }
    .fallout-progress-segment:nth-child(3) { animation-delay: 0.2s; }
    .fallout-progress-segment:nth-child(4) { animation-delay: 0.3s; }
    .fallout-progress-segment:nth-child(5) { animation-delay: 0.4s; }
    .fallout-progress-segment:nth-child(6) { animation-delay: 0.5s; }
    .fallout-progress-segment:nth-child(7) { animation-delay: 0.6s; }
    .fallout-progress-segment:nth-child(8) { animation-delay: 0.7s; }
    @keyframes segment-pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.4; }
    }
    /* BOTAO CONTINUAR FALLOUT */
    .fallout-continue-btn {
        margin-top: 20px;
    }
    .fallout-continue-btn button {
        background: transparent !important;
        border: 2px solid var(--pip-green) !important;
        color: var(--pip-green) !important;
        font-family: 'VT323', monospace !important;
        font-size: 1.2rem !important;
        padding: 10px 30px !important;
        cursor: pointer;
        animation: btn-glow 1.5s infinite;
    }
    .fallout-continue-btn button:hover {
        background: var(--pip-green) !important;
        color: #000 !important;
        box-shadow: 0 0 20px var(--pip-green);
    }
    @keyframes btn-glow {
        0%, 100% { box-shadow: 0 0 5px var(--pip-green); }
        50% { box-shadow: 0 0 15px var(--pip-green); }
    }
    
    /* 9. HEADERS */
    h1 {
        border-bottom: 2px solid var(--pip-green);
        padding-bottom: 10px;
        text-transform: uppercase;
        letter-spacing: 4px;
        text-align: center;
        background: rgba(20, 249, 20, 0.1);
        border-radius: 10px;
        margin-bottom: 20px;
    }

""", unsafe_allow_html=True)


@st.cache_resource
def load_config():
    """Wrapper com cache para carregar configurações."""
    return core.get_config_data()


@st.cache_resource
def get_llm():
    """Wrapper com cache para criar LLM."""
    return core.create_llm()


def render_ai_loading(phase_num: int, total_phases: int, phase_text: str, icon: str = "🤖"):
    """Renderiza loading fullscreen com GIF animado de caminhada."""
    import base64
    import os
    
    # Carregar imagem do Agente Fallout (Walking)
    img_path = os.path.join(os.path.dirname(__file__), "assets", "fallout_agent_walking.png")
    
    try:
        with open(img_path, "rb") as f:
            img_base64 = base64.b64encode(f.read()).decode()
        img_html = f'<img src="data:image/png;base64,{img_base64}" class="walking-gif" />'
    except:
        img_html = '<div class="loading-character-fallback">🚶</div>'
    
    # Gerar segmentos da barra de progresso estilo Fallout
    segments = ''.join(['<div class="fallout-progress-segment"></div>' for _ in range(8)])
    
    html = f'''
    <div class="fullscreen-loading-overlay">
        <div class="loading-content">
            {img_html}
            <div class="loading-text" style="color: #14f914; font-family: 'VT323', monospace; font-size: 1.3rem;">{phase_text}</div>
            <div class="fallout-progress-bar">
                {segments}
            </div>
        </div>
    </div>
    '''
    return html


def render_success_overlay(message: str, button_key: str):
    """Renderiza overlay de sucesso fullscreen com Agente Fallout dando joinha.
    O usuário clica na imagem para continuar, igual ao Fallout."""
    import base64
    import os
    
    img_path = os.path.join(os.path.dirname(__file__), "assets", "fallout_agent_ok.png")
    try:
        with open(img_path, "rb") as f:
            img_base64 = base64.b64encode(f.read()).decode()
        img_src = f"data:image/png;base64,{img_base64}"
    except:
        img_src = None
    
    return img_src, message


def show_success_screen(container, message: str, button_key: str):
    """Mostra tela de sucesso fullscreen por alguns segundos e fecha sozinha."""
    import base64
    import os
    import time
    
    img_path = os.path.join(os.path.dirname(__file__), "assets", "fallout_agent_ok.png")
    try:
        with open(img_path, "rb") as f:
            img_base64 = base64.b64encode(f.read()).decode()
        img_html = f'<img src="data:image/png;base64,{img_base64}" class="success-character" />'
    except:
        img_html = '<div style="font-size: 80px;">👍</div>'
    
    # Mostrar overlay fullscreen com imagem
    container.markdown(f'''
    <div class="fullscreen-loading-overlay">
        <div class="loading-content">
            {img_html}
            <div class="loading-text" style="color: #14f914; font-family: 'VT323', monospace; font-size: 1.5rem; margin-top: 10px;">{message}</div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # Aguarda 3 segundos para o usuário ver a imagem
    time.sleep(3)
    
    # Limpa o overlay
    container.empty()
    
    return True


def execute_with_fallback(crew_func, config, inputs, status_container=None):
    """Executa crew com fallback automático para outros modelos."""
    import time
    
    # Loop infinito para garantir que a task seja executada eventualmente
    while True:
        try:
            llm = core.create_llm()
            crew = crew_func(config, llm)
            return crew.kickoff(inputs=inputs)
        except Exception as e:
            error_str = str(e)
            
            # Checar se é erro de cota (429)
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "quota" in error_str.lower():
                
                # 1. Tentar trocar para o próximo modelo da lista
                if core.switch_to_next_model():
                    new_model = core.get_current_model()
                    msg = f"⚠️ Quota do modelo anterior esgotada! Trocando para: **{new_model}**"
                    if status_container:
                        status_container.warning(msg)
                    else:
                        print(msg)
                    time.sleep(2)
                    continue # Tenta novamente imediatamente com o novo modelo
                
                # 2. Se não tem mais modelos, extrair tempo de espera e aguardar
                else:
                    import re
                    wait_time = 20.0 # Default fallback
                    
                    try:
                        # Extrair segundos: "Please retry in 47.506s"
                        match = re.search(r"retry in (\d+(\.\d+)?)s", error_str)
                        if match:
                            wait_time = float(match.group(1)) + 2.0 # Buffer de 2s para segurança
                    except:
                        pass
                    
                    msg = f"⏳ Todos os modelos sem cota. Aguardando {wait_time:.1f}s para liberar..."
                    if status_container:
                         status_container.error(msg)
                    else:
                         print(msg)
                    
                    time.sleep(wait_time)
                    core.reset_model() # Voltar para o primeiro modelo (Flash)
                    
                    if status_container:
                        status_container.info("🔄 Tentando novamente com o modelo principal...")
                    
                    continue # Reinicia o ciclo
            
            # Se for outro erro (não cota), lança exceção e para
            raise
    
    return None


def main():
    st.markdown('<h1 class="main-header">🤖 Assistente de Desenvolvimento</h1>', unsafe_allow_html=True)
    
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
        
        st.divider()
        st.markdown("### 🤖 Modelo Ativo")
        current_model = core.get_current_model()
        st.code(current_model, language=None)
        if st.button("🔄 Resetar Modelo"):
            core.reset_model()
            st.rerun()
    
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
                loading_container = st.empty()
                total_phases = 2 if use_reviewer else 1
                
                loading_container.markdown(
                    render_ai_loading(1, total_phases, "Gerando task formal..."),
                    unsafe_allow_html=True
                )
                loading_container.markdown(
                    render_ai_loading(1, total_phases, "Gerando task formal..."),
                    unsafe_allow_html=True
                )
                
                # Wrapper para fallback
                translator_func = lambda c, l: core.create_task_translator_crew(c, l)
                
                result = execute_with_fallback(
                    translator_func,
                    config,
                    inputs={'user_request': user_input},
                    status_container=None
                )
                
                if hasattr(result, 'pydantic') and result.pydantic:
                    task = result.pydantic
                    
                    # --- REVISOR ---
                    if use_reviewer:
                        loading_container.markdown(
                            render_ai_loading(2, total_phases, "Revisando qualidade..."),
                            unsafe_allow_html=True
                        )
                        # Wrapper para fallback (Reviewer precisa de argumento extra)
                        reviewer_func = lambda c, l: core.create_reviewer_crew(c, l, core.TaskOutput)
                        
                        review_result = execute_with_fallback(
                            reviewer_func,
                            config,
                            inputs={
                                'content_type': 'Task',
                                'original_content': task.model_dump_json(indent=2)
                            },
                            status_container=None
                        )
                        
                        if hasattr(review_result, 'pydantic') and review_result.pydantic:
                            task = review_result.pydantic
                    # ---------------
                    
                    # Mostrar tela de sucesso (fecha sozinha após 3s)
                    show_success_screen(loading_container, "TASK CONCLUÍDA!", "dismiss_task")
                    
                    tipo_emoji = {'feature': '✨', 'bugfix': '🐛', 'refactor': '♻️', 'visual': '🎨', 'docs': '📝'}
                    emoji = tipo_emoji.get(task.tipo, '📌')
                    
                    st.markdown(f"**Tipo:** {emoji} {task.tipo}")
                    
                    st.markdown("**Título:** *(clique no ícone para copiar)*")
                    st.code(task.titulo, language=None)
                    
                    st.markdown("**Descrição:** *(clique no ícone para copiar)*")
                    st.code(task.descricao, language=None)
                    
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
                loading_container = st.empty()
                total_phases = 2 if use_reviewer else 1
                
                loading_container.markdown(
                    render_ai_loading(1, total_phases, "Gerando commit e PR..."),
                    unsafe_allow_html=True
                )
                loading_container.markdown(
                    render_ai_loading(1, total_phases, "Gerando commit e PR..."),
                    unsafe_allow_html=True
                )
                
                # Wrapper para fallback
                commit_func = lambda c, l: core.create_commit_generator_crew(c, l)
                
                result = execute_with_fallback(
                    commit_func,
                    config,
                    inputs={
                        'user_request': user_input,
                        'branch_name': branch_name if branch_name else "não informada"
                    },
                    status_container=None
                )
                
                if hasattr(result, 'pydantic') and result.pydantic:
                    commit = result.pydantic

                    # --- REVISOR ---
                    if use_reviewer:
                        loading_container.markdown(
                            render_ai_loading(2, total_phases, "Revisando qualidade..."),
                            unsafe_allow_html=True
                        )
                        # Wrapper para fallback
                        reviewer_func = lambda c, l: core.create_reviewer_crew(c, l, core.CommitOutput)
                        
                        review_result = execute_with_fallback(
                            reviewer_func,
                            config,
                            inputs={
                                'content_type': 'Commit',
                                'original_content': commit.model_dump_json(indent=2)
                            },
                            status_container=None
                        )

                        if hasattr(review_result, 'pydantic') and review_result.pydantic:
                            commit = review_result.pydantic
                    # ---------------
                    
                    # Mostrar tela de sucesso (fecha sozinha após 3s)
                    show_success_screen(loading_container, "COMMIT CONCLUÍDO!", "dismiss_commit")
                    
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
                        st.markdown("**Descrição:** *(clique no ícone para copiar)*")
                        st.code(commit.pr_descricao, language=None)
                        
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
                
                # Container para o loading animado e status
                loading_container = st.empty()
                status_container = st.empty()
                
                # Fase 1: Gerar Task (com fallback automático)
                loading_container.markdown(
                    render_ai_loading(1, 4, "Gerando task..."),
                    unsafe_allow_html=True
                )
                task_result = execute_with_fallback(
                    core.create_task_translator_crew, 
                    config, 
                    {'user_request': user_input},
                    status_container
                )
                
                task_output = None
                if hasattr(task_result, 'pydantic') and task_result.pydantic:
                    task_output = task_result.pydantic
                    
                    # Fase 2: Revisor analisa Task
                    if use_reviewer:
                        loading_container.markdown(
                            render_ai_loading(2, 4, "Revisando task..."),
                            unsafe_allow_html=True
                        )
                        # Wrapper para fallback
                        reviewer_func = lambda c, l: core.create_reviewer_crew(c, l, core.TaskOutput)
                        
                        review_result = execute_with_fallback(
                            reviewer_func,
                            config,
                            inputs={
                                'content_type': 'Task',
                                'original_content': task_output.model_dump_json(indent=2)
                            },
                            status_container=status_container
                        )
                        
                        if hasattr(review_result, 'pydantic') and review_result.pydantic:
                            task_output = review_result.pydantic
                
                # Fase 3: Gerar Commit
                loading_container.markdown(
                    render_ai_loading(3, 4, "Gerando commit e PR..."),
                    unsafe_allow_html=True
                )
                commit_input = f"Título: {task_output.titulo}\n\nDescrição: {task_output.descricao}" if task_output else user_input
                # Fase 3: Gerar Commit
                loading_container.markdown(
                    render_ai_loading(3, 4, "Gerando commit e PR..."),
                    unsafe_allow_html=True
                )
                commit_input = f"Título: {task_output.titulo}\n\nDescrição: {task_output.descricao}" if task_output else user_input
                
                # Wrapper para fallback
                commit_func = lambda c, l: core.create_commit_generator_crew(c, l)
                
                commit_result = execute_with_fallback(
                    commit_func,
                    config,
                    inputs={
                        'user_request': commit_input,
                        'branch_name': branch_name if branch_name else "não informada"
                    },
                    status_container=status_container
                )
                
                # Resultados
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### 📋 Task Gerada")
                    if task_output:
                        tipo_emoji = {'feature': '✨', 'bugfix': '🐛', 'refactor': '♻️', 'visual': '🎨', 'docs': '📝'}
                        emoji = tipo_emoji.get(task_output.tipo, '📌')
                        
                        st.markdown(f"**Tipo:** {emoji} {task_output.tipo}")
                        
                        st.markdown("**Título:** *(clique no ícone para copiar)*")
                        st.code(task_output.titulo, language=None)
                        
                        st.markdown("**Descrição:** *(clique no ícone para copiar)*")
                        st.code(task_output.descricao, language=None)
                        
                        if task_output.sugestao_divisao:
                            st.warning(f"⚠️ {task_output.sugestao_divisao}")
                
                with col2:
                    st.markdown("### 🚀 Commit e PR")
                    if hasattr(commit_result, 'pydantic') and commit_result.pydantic:
                        commit = commit_result.pydantic

                        # Fase 4: Revisor analisa Commit
                        if use_reviewer:
                            loading_container.markdown(
                                render_ai_loading(4, 4, "Revisando commit..."),
                                unsafe_allow_html=True
                            )
                            # Wrapper para fallback
                            reviewer_func = lambda c, l: core.create_reviewer_crew(c, l, core.CommitOutput)
                            
                            review_result = execute_with_fallback(
                                reviewer_func,
                                config,
                                inputs={
                                    'content_type': 'Commit',
                                    'original_content': commit.model_dump_json(indent=2)
                                },
                                status_container=status_container
                            )
                            
                            if hasattr(review_result, 'pydantic') and review_result.pydantic:
                                commit = review_result.pydantic
                        
                        # Mostrar tela de sucesso (fecha sozinha após 3s)
                        show_success_screen(loading_container, "PIPELINE COMPLETO!", "dismiss_pipeline")
                        
                        tipo_emoji = {'feat': '✨', 'fix': '🐛', 'refactor': '♻️', 'style': '💅', 'docs': '📝',
                                     'test': '🧪', 'perf': '⚡', 'build': '🏗️', 'chore': '🔧', 'ci': '🔄',
                                     'cleanup': '🧹', 'remove': '🗑️'}
                        emoji = tipo_emoji.get(commit.tipo, '📌')
                        
                        st.markdown(f"**Tipo:** {emoji} {commit.tipo}")
                        st.markdown(f"**Título:** {commit.titulo}")
                        
                        st.markdown("**Comando Git:**")
                        st.code(commit.comando_git, language="bash")
                        
                        st.markdown("### 📝 Pull Request")
                        st.markdown(f"**Título:** {commit.pr_titulo}")
                        st.markdown("**Descrição:** *(clique no ícone para copiar)*")
                        st.code(commit.pr_descricao, language=None)
                        
                        if commit.rastreabilidade:
                            st.info(f"🔗 **Rastreabilidade:** {commit.rastreabilidade}")
                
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