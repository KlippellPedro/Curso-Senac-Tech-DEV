"""Backups consistentes do banco SQLite e dos arquivos legados existentes."""
import os
import shutil
import sqlite3
from datetime import datetime
from config import DATABASE_DIR, BACKUP_DIR
from utils.persistencia import DB_PATH


def criar_backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    destino = os.path.join(BACKUP_DIR, "backup_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(destino, exist_ok=True)
    if os.path.exists(DB_PATH):
        origem = sqlite3.connect(DB_PATH)
        copia = sqlite3.connect(os.path.join(destino, "ct_fight_pro.db"))
        try:
            origem.backup(copia)
        finally:
            copia.close()
            origem.close()
    # Copia apenas os JSON legados; não copia WAL/SHM ativos por serem arquivos temporários do SQLite.
    for nome in os.listdir(DATABASE_DIR):
        origem = os.path.join(DATABASE_DIR, nome)
        if nome.endswith(".json") and os.path.isfile(origem):
            shutil.copy2(origem, os.path.join(destino, nome))
    return destino


def backup_automatico():
    destino = criar_backup()
    pastas = sorted((os.path.join(BACKUP_DIR, nome) for nome in os.listdir(BACKUP_DIR)
                     if nome.startswith("backup_") and os.path.isdir(os.path.join(BACKUP_DIR, nome))),
                    key=os.path.getmtime)
    for pasta in pastas[:-30]:
        shutil.rmtree(pasta, ignore_errors=True)
    return destino
