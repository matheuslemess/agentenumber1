import unittest
import sys
import os
from dotenv import load_dotenv

# Adiciona o diretório raiz ao path para importar core e models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import core
from models import TaskOutput, CommitOutput

class TestAgentIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Configuração inicial executada uma vez antes dos testes."""
        # Carrega variáveis de ambiente
        load_dotenv()
        
        # Valida API Key
        if not os.getenv("GOOGLE_API_KEY"):
            raise ValueError("GOOGLE_API_KEY não encontrada. Configure o .env")
            
        print("\nInicializando Core para testes...")
        cls.config = core.get_config_data()
        cls.llm = core.create_llm()

    def test_01_translator_crew_structure(self):
        """Teste de Integração: Tradutor Técnico (Output Pydantic)"""
        print("\nTestando Tradutor Técnico...")
        
        user_input = "Arrumamos o botão de login que estava desalinhado no mobile. Mudei o padding para 10px."
        
        crew = core.create_task_translator_crew(self.config, self.llm)
        result = crew.kickoff(inputs={'user_request': user_input})
        
        # Validações
        self.assertTrue(hasattr(result, 'pydantic'), "Resultado deve ter atributo 'pydantic'")
        self.assertIsNotNone(result.pydantic, "Atributo pydantic não pode ser None")
        self.IsInstance(result.pydantic, TaskOutput, "Output deve ser instância de TaskOutput")
        
        task = result.pydantic
        print(f"   Título gerado: {task.titulo}")
        print(f"   Tipo detectado: {task.tipo}")
        
        # Validar campos obrigatórios
        self.assertTrue(len(task.titulo) > 10, "Título muito curto")
        self.assertTrue(len(task.descricao) > 20, "Descrição muito curta")
        self.assertIn(task.tipo, ['feature', 'bugfix', 'refactor', 'visual', 'docs'], "Tipo inválido")

    def test_02_commit_crew_structure(self):
        """Teste de Integração: Gerador de Commits (Output Pydantic)"""
        print("\nTestando Gerador de Commits...")
        
        # Nota: Este input deve acionar a leitura do PDF
        user_input = "Título: Correção de Layout Mobile\nDescrição: Foi corrigido o alinhamento do botão de login via CSS."
        
        crew = core.create_commit_generator_crew(self.config, self.llm)
        result = crew.kickoff(inputs={
            'user_request': user_input,
            'branch_name': 'fix/login-mobile-alignment'
        })
        
        # Validações
        self.assertTrue(hasattr(result, 'pydantic'), "Resultado deve ter atributo 'pydantic'")
        self.assertIsNotNone(result.pydantic, "Atributo pydantic não pode ser None")
        self.IsInstance(result.pydantic, CommitOutput, "Output deve ser instância de CommitOutput")
        
        commit = result.pydantic
        print(f"   Commit gerado: {commit.titulo}")
        print(f"   Comando Git: {commit.comando_git}")
        
        # Validar consistência
        self.assertTrue(commit.comando_git.startswith("git commit"), "Comando deve começar com git commit")
        self.assertTrue(len(commit.pr_descricao) > 10, "Descrição do PR vazia")

    def IsInstance(self, obj, cls, msg=None):
        """Wrapper para compatibilidade e mensagem clara"""
        self.assertTrue(isinstance(obj, cls), msg or f"Objeto {type(obj)} não é instância de {cls}")

if __name__ == '__main__':
    unittest.main()
