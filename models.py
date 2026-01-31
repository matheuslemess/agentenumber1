from pydantic import BaseModel, Field
from typing import Optional, List


class TaskOutput(BaseModel):
    """Modelo de saída da tarefa gerada pelo Tradutor Técnico."""
    
    titulo: str = Field(
        description="Título formal, conciso e descritivo da task. Deve ser em português formal, sem verbos no infinitivo. Ex: 'Correções de Layout Mobile e Limpeza de Código'"
    )
    
    descricao: str = Field(
        description="Descrição detalhada em parágrafo único (prosa). DEVE usar voz passiva e tempo verbal passado. Ex: 'Foi corrigido...', 'Realizou-se...', 'Implementou-se...'. Manter todos os termos técnicos (.tsx, .ts, Tailwind) intactos."
    )
    
    tipo: str = Field(
        description="Classificação da task. Valores possíveis: 'feature' (funcionalidade nova), 'bugfix' (correção de bug), 'refactor' (refatoração/limpeza), 'visual' (ajustes de UI/CSS), 'docs' (documentação)"
    )
    
    arquivos_afetados: List[str] = Field(
        default=[],
        description="Lista de arquivos mencionados na anotação original. Incluir extensões (.tsx, .ts, .py, etc). Se nenhum arquivo foi mencionado, retornar lista vazia."
    )
    
    sugestao_divisao: Optional[str] = Field(
        default=None,
        description="Se foram detectados contextos semânticos DIFERENTES (ex: Backend + Frontend, Feature + Refactor), sugerir como dividir as tasks. Se tudo pertence ao mesmo contexto, retornar null."
    )


class CommitOutput(BaseModel):
    """Modelo de saída para commits e PRs gerados seguindo padrão COTIN."""
    
    tipo: str = Field(
        description="Tipo semântico do commit. Valores: 'feat', 'fix', 'refactor', 'style', 'docs', 'test', 'perf', 'build', 'chore', 'ci', 'cleanup', 'remove'. Escolha baseada no contexto da mudança."
    )
    
    titulo: str = Field(
        description="Título do commit no formato '[tipo]: [Verbo presente 3ª pessoa] [objeto]'. Máximo 72 caracteres. Ex: 'refactor: Remove uso de !important no Badge'"
    )
    
    detalhes: List[str] = Field(
        description="Lista de detalhes do commit. Cada item descreve uma mudança específica, usando verbo no presente. Ex: ['Padroniza cores usando variáveis CSS', 'Remove console.log de depuração']"
    )
    
    comando_git: str = Field(
        description="Comando git completo e pronto para copiar e colar. Formato: git commit -m \"título\" -m \"- detalhe1\" -m \"- detalhe2\""
    )
    
    pr_titulo: str = Field(
        description="Título do Pull Request. Geralmente igual ao título do commit principal."
    )
    
    pr_descricao: str = Field(
        description="Descrição do Pull Request. Deve responder: O que foi feito? Por que foi feito? Formato em prosa ou lista."
    )
    
    rastreabilidade: Optional[str] = Field(
        default=None,
        description="Link para rastreabilidade. Se a branch contém pbi_XXXXX/task_YYYYY, retornar '#Task YYYYY' ou '#PBI XXXXX'. Se não informado, retornar null."
    )
