import os 
import json
class Persistencia:
    @staticmethod
    def inicializar_diretorios():
        """Garante que as pastas do banco de dados e backup existam antes do app rodar"""
        from config import DATA_DIR, BACKUP_DIR
        os.makedirs(DATA_DIR, exist_ok=True) # Cria a pasta database se ela não existir
        os.makedirs(BACKUP_DIR, exist_ok=True) # Cria a pasta backups se ela não existir
    
    @staticmethod
    def salvar(caminho_arquivo: str, dados: list or dict) -> bool:
        try:
            Persistencia.inicializar_diretorios()
            with open(caminho_arquivo, "w", encoding='utf-8') as arquivo:
                json.dump(dados, arquivo, indent=4, ensure_ascii=False)
            return True
        except Exception as erro:
            print(f"Erro ao salvar o arquivo {caminho_arquivo}: {erro}")
            return False
    
    @staticmethod
    def carregar(caminho_arquivo: str, estrutura_padrao: list or dict) -> list or dict:
        """Carregar dados de um arquivo JSON. Se o arquivo não existir, cria com a estrutura padrão indormanda (geralmente uma lista ou dicionario vazio)"""
        if not os.path.exists(caminho_arquivo):
            Persistencia.salvar(caminho_arquivo, estrutura_padrao)
            return estrutura_padrao
        
        try:
            with open(caminho_arquivo, 'r', encoding='utf-8') as arquivo:
                return json.load(arquivo)
        except Exception as erro:
            print(f"Erro ao carregar o arquivo {caminho_arquivo}: {erro}")
            return estrutura_padrao
        