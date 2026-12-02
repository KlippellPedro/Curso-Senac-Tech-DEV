"""Importa o módulo para manipulação de caminhos de arquivos e diretórios"""
import os
"""Define o diretório base do projeto como a pasta onde este arquivo
config.py está localizada"""
BASE_DIR=os.path.dirname(os.path.abspath(__file__))
"""Define os caminhos absolutos para as pastas de dados, assents e backup"""
DATA_DIR= os.path.join(BASE_DIR, "database")
ASSENTS_DIR=os.path.join(BASE_DIR, "assents")
BACKUP_DIR=os.path.join(BASE_DIR, "backups")

"""Define os caminhos especificos para cada arquivo do banco de dados JSON"""
FILE_USUARIOS=os.path.join(DATA_DIR, "usuarios.json")
FILE_PRODUTOS=os.path.join(DATA_DIR, "produtos.json")
FILE_VENDAS=os.path.join(DATA_DIR, "vendas.json")
FILE_CONFIG=os.path.join(DATA_DIR, "configuracoes.json")

"""Configurações do tema visual. Dicionario de cores hexadecimais para manter a consistência visual em todas as telas"""
TEMA_CORES={
    "primaria": "#4cc9f0", # Tom principal do sistema
    "secundaria": "#7209b7", # Para destaques e menus selecionados
    "fundo_escuro": "#1a1a1a", # Cor de funco para o modo escuro
    "fundo_claro": "#f8f9fa", # Cor de fundo para o modo claro
    "card_escuro": "#2d2d2d", # Cor de fundo dos cards no modo escuro
    "card_claro": "#ffffff", # Cor de fundo dos cards no modo claro
    "texto_escuro": "#ffffff", # Cor do texto em modo escuro
    "texto_claro": "#212529", # Cor do texto em modo claro
    "sucesso": "#2ecc71", # Para indicadores de sucesso/vendas
    "alerta": "#e74c3c" # Para estoque baixo ou cancelamentos
}
"""Define as taxas de desconto (valores negativos) e acréscimos (valores positivos)"""
REGRAS_PAGAMENTO={
    "Dinheiro": {"fator": -0.05, "descricao": "5% de desconto"},
    "PIX": {"fator": -0.05, "descricao": "5% de desconto"},
    "Débito": {"fator": -0.02, "descricao": "2% de desconto"},
    "Crédito 1x": {"fator": 0.00, "descricao": "Preço normal"},
    "Crédito 2x": {"fator": 0.03, "descricao": "3% de acrescimo"},
    "Crédito 3x": {"fator": 0.05, "descricao": "5% de acrescimo"},
}