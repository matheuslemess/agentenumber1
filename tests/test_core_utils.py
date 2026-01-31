import unittest
import os
import shutil
import tempfile
from unittest.mock import MagicMock, patch
import core
import sys

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class TestCoreUtils(unittest.TestCase):
    def setUp(self):
        # Cria diretórios temporários para testes
        self.test_dir = tempfile.mkdtemp()
        self.history_dir = os.path.join(self.test_dir, "history")
        self.knowledge_dir = os.path.join(self.test_dir, "knowledge")
        os.makedirs(self.history_dir)
        os.makedirs(self.knowledge_dir)
        
        # Patch nas constantes do core para usar diretórios de teste
        self.patcher_history = patch('core.HISTORY_DIR', self.history_dir)
        self.patcher_pdf = patch('core.PDF_PATH', os.path.join(self.knowledge_dir, "rules.pdf"))
        
        self.patcher_history.start()
        self.patcher_pdf.start()

    def tearDown(self):
        # Remove diretórios temporários e para os patches
        shutil.rmtree(self.test_dir)
        self.patcher_history.stop()
        self.patcher_pdf.stop()

    def test_get_history_list_empty(self):
        """Testa retorno de lista vazia quando não há histórico."""
        files = core.get_history_list()
        self.assertEqual(files, [])

    def test_get_history_list_ordered(self):
        """Testa se a lista de histórico está ordenada por data (mais recente primeiro)."""
        # Cria arquivos com timestamps diferentes
        file1 = os.path.join(self.history_dir, "old.md")
        file2 = os.path.join(self.history_dir, "new.md")
        
        with open(file1, 'w') as f: f.write("old")
        os.utime(file1, (1000, 1000)) # Data antiga
        
        with open(file2, 'w') as f: f.write("new")
        os.utime(file2, (2000, 2000)) # Data recente
        
        files = core.get_history_list()
        self.assertEqual(files, ["new.md", "old.md"])

    def test_read_history_item_valid(self):
        """Testa leitura de item válido do histórico."""
        filename = "test.md"
        content = "# Test Content"
        with open(os.path.join(self.history_dir, filename), 'w') as f:
            f.write(content)
            
        read_content = core.read_history_item(filename)
        self.assertEqual(read_content, content)

    def test_read_history_item_invalid(self):
        """Testa leitura de item inexistente."""
        content = core.read_history_item("nonexistent.md")
        self.assertTrue(content.startswith("# Erro"))

    @patch('core.read_pdf_content')  # Mock para não tentar ler PDF real
    def test_update_knowledge_base_creates_backup(self, mock_read_pdf):
        """Testa se o mecanismo de backup é acionado ao atualizar a base."""
        mock_read_pdf.return_value = "Mock Content"
        
        # Cria arquivo original
        original_pdf = os.path.join(self.knowledge_dir, "rules.pdf")
        with open(original_pdf, 'wb') as f:
            f.write(b"Original Content")
            
        # Mock do arquivo de upload (objeto similar ao UploadedFile do Streamlit)
        mock_upload = MagicMock()
        mock_upload.getbuffer.return_value = b"New Content"
        
        # Executa atualização
        msg = core.update_knowledge_base(mock_upload)
        
        # Verificações
        self.assertIn("sucesso", msg)
        
        # Verifica se o arquivo novo foi salvo
        with open(original_pdf, 'rb') as f:
            self.assertEqual(f.read(), b"New Content")
        
        # Verifica se existe um arquivo de backup
        files = os.listdir(self.knowledge_dir)
        backups = [f for f in files if f.startswith("backup_") and f.endswith(".pdf")]
        self.assertTrue(len(backups) > 0, "Nenhum backup foi criado!")

if __name__ == '__main__':
    unittest.main()
