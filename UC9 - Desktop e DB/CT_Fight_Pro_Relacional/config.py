import os  # Importa o módulo os, que permite interagir com o sistema operacional, manipular caminhos de arquivos e criar pastas.

APP_NAME = "CT Fight Pro"  # Define o nome do sistema, que será utilizado para identificar a aplicação.

BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # Obtém o caminho absoluto da pasta onde este arquivo Python está localizado.

DATABASE_DIR = os.path.join(BASE_DIR, "database")  # Cria o caminho completo da pasta database, utilizada para armazenar arquivos relacionados ao banco de dados.

ASSETS_DIR = os.path.join(BASE_DIR, "assets")  # Cria o caminho completo da pasta assets, utilizada para armazenar recursos do sistema, como imagens, ícones e logotipos.

BACKUP_DIR = os.path.join(BASE_DIR, "backups")  # Cria o caminho completo da pasta backups, utilizada para armazenar cópias de segurança dos dados.

WINDOW_SIZE = "1280x800"  # Define o tamanho inicial da janela do sistema, com 1280 pixels de largura e 800 pixels de altura.

COLORS = {  # Cria um dicionário que centraliza as cores utilizadas na interface gráfica do sistema.
    "background": "#101820",  # Define a cor de fundo principal da aplicação, utilizando um tom escuro.
    "panel": "#1B2733",  # Define a cor de fundo dos painéis e das áreas de conteúdo.
    "panel_light": "#263746",  # Define uma cor mais clara para painéis secundários e elementos que precisam de destaque.
    "primary": "#D4A72C",  # Define a cor primária do sistema, um tom dourado utilizado em botões e elementos de destaque.
    "primary_hover": "#B98D17",  # Define a cor dos elementos primários quando o mouse passa sobre eles, caso esse comportamento seja implementado.
    "text": "#F5F7FA",  # Define a cor principal dos textos, utilizando um tom quase branco para facilitar a leitura sobre fundos escuros.
    "muted": "#B8C2CC",  # Define uma cor secundária para textos menos destacados, como legendas e informações complementares.
    "danger": "#C0392B",  # Define a cor utilizada para indicar ações perigosas, erros ou operações de exclusão.
    "success": "#218C5B",  # Define a cor utilizada para indicar sucesso, confirmações ou operações concluídas.
}  # Finaliza a definição do dicionário de cores.

for pasta in (DATABASE_DIR, ASSETS_DIR, BACKUP_DIR):  # Percorre os caminhos das três pastas definidas anteriormente, um de cada vez.
    os.makedirs(pasta, exist_ok=True)  # Cria a pasta correspondente, incluindo pastas intermediárias se necessário; se ela já existir, não gera erro.