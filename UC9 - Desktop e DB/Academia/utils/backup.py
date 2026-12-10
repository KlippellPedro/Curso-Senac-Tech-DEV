import os 
import shutil
import sqlite3
from datetime import datetime
from config import DATABASE_DIR, BACKEND_DIR
from utils.persistencia import DB_PATH

def criar_backup():
    """Cria um backup do banco de dados atual em um arquivo .db com timestamp"""
    os.makedirs(BACKEND_DIR, exist_ok=True)
    destino=os.path.join(BACKEND_DIR, f"backup_"+datetime.now().strftime('%Y%m%d_%H%M%S'))
    os.makedirs(destino,exist_ok=True)
    if os.path.exists(DB_PATH):
        origem=sqlite3.connect(DB_PATH)
        copia=sqlite3.connect(os.path.join(destino, "ct_fight.db"))
        try:
            origem.backup(copia)
        finally:
            copia.close()
            origem.close()
    for nome in os.listdir(DATABASE_DIR):
        origem=os.path.join(DATABASE_DIR,nome)
        if nome.endswith(".json") and os.path.isfile(origem):
            shutil.copy2(origem, os.path.join(destino,nome))
    return destino

def backup_automatico():
    destino=criar_backup()
    pastas=sorted((os.path.join(BACKEND_DIR, nome) for nome in os.listdir(BACKEND_DIR) if nome.startswith("backup_") and os.path.isdir(os.path.join(BACKEND_DIR, nome))), key=os.path.getmtime)
    for pasta in pastas[:-5]:
        shutil.rmtree(pasta, ignore_errors=True)
    return destino