import os
APP_NAME="CT fight"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR=os.path.join(BASE_DIR, "database")
ASSETS_DIR=os.path.join(BASE_DIR, "assets")
BACKEND_DIR=os.path.join(BASE_DIR, "backend")
WINDOW_SIZE="1280X800" # define o tamanho inicial da tela do sistema

COLORS={ # Cria um dicionario das cores utilizadas na interface gráfica do sistema
    "background": "#101820",
    "painel": "#1b2733",
    "panel_light": "#263746",
    "primary": "#d4a72c",
    "primary_hover": "#b98d17",
    "text": "#f5f7fa",
    "muted": "#b8c2cc",
    "danger": "#c0392b",
    "success": "#218c5b"
}
for pasta in (DATABASE_DIR, ASSETS_DIR, BACKEND_DIR): # Cria as pastas do sistema caso elas não existam    
    os.makedirs(pasta, exist_ok=True)
    # Cria a pasta correspondente, incluindo pasta intermediarias se necessario, se ela existir, não gera erro