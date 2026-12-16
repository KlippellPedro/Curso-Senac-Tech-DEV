"""Persistência do CT Fight Pro usando SQLite, chaves estrangeiras e transações.

A primeira execução importa os antigos arquivos JSON uma única vez, preservando IDs.
A API pública mantém os métodos usados pelo restante do projeto.
"""
import json
import os
import sqlite3
from contextlib import contextmanager
from config import DATABASE_DIR

DB_PATH = os.path.join(DATABASE_DIR, "ct_fight_pro.db")

# Colunas relacionais reais. Os dados completos também são preservados em data_json.
RELACOES = {
    "matriculas": {"aluno_id": ("alunos", "id"), "plano_id": ("planos", "id")},
    "pagamentos": {"matricula_id": ("matriculas", "id"), "aluno_id": ("alunos", "id")},
    "frequencias": {"aluno_id": ("alunos", "id")},
    "vendas": {"produto_id": ("produtos", "id")},
    "movimentacoes_estoque": {"produto_id": ("produtos", "id"), "venda_id": ("vendas", "id")},
}
COLECOES = ["alunos", "professores", "modalidades", "planos", "matriculas", "pagamentos",
            "despesas", "frequencias", "produtos", "vendas", "movimentacoes_estoque",
            "fechamentos_caixa", "usuarios", "configuracoes"]


class Persistencia:
    """Camada simples de acesso ao banco, compatível com a API anterior em JSON."""

    @staticmethod
    def caminho(nome):
        return os.path.join(DATABASE_DIR, f"{nome}.json")

    @classmethod
    def _conectar(cls):
        os.makedirs(DATABASE_DIR, exist_ok=True)
        conexao = sqlite3.connect(DB_PATH, timeout=15)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
        conexao.execute("PRAGMA journal_mode = WAL")
        return conexao

    @classmethod
    def inicializar(cls):
        """Cria o esquema e importa JSON legado somente se o banco estiver vazio."""
        with cls._conectar() as con:
            con.execute("CREATE TABLE IF NOT EXISTS app_meta (chave TEXT PRIMARY KEY, valor TEXT NOT NULL)")
            for nome in COLECOES:
                colunas = ["id INTEGER PRIMARY KEY AUTOINCREMENT", "data_json TEXT NOT NULL"]
                for campo, (tabela_ref, coluna_ref) in RELACOES.get(nome, {}).items():
                    colunas.append(f'{campo} INTEGER NULL REFERENCES {tabela_ref}({coluna_ref}) ON DELETE RESTRICT')
                if nome == "produtos":
                    colunas += ["quantidade_num REAL NOT NULL DEFAULT 0", "estoque_minimo_num REAL NOT NULL DEFAULT 0"]
                con.execute(f'CREATE TABLE IF NOT EXISTS "{nome}" ({", ".join(colunas)})')
            # Evolução segura para bancos criados por versões anteriores deste módulo.
            cls._garantir_coluna(con, "vendas", "produto_id", "INTEGER NULL REFERENCES produtos(id) ON DELETE RESTRICT")
            cls._garantir_coluna(con, "movimentacoes_estoque", "produto_id", "INTEGER NULL REFERENCES produtos(id) ON DELETE RESTRICT")
            cls._garantir_coluna(con, "movimentacoes_estoque", "venda_id", "INTEGER NULL REFERENCES vendas(id) ON DELETE RESTRICT")
            importado = con.execute("SELECT 1 FROM app_meta WHERE chave='json_imported'").fetchone()
            if not importado and cls._json_legado_existe():
                cls._importar_json_legado(con)
                con.execute("INSERT OR REPLACE INTO app_meta (chave, valor) VALUES ('json_imported', '1')")

    @staticmethod
    def _garantir_coluna(con, tabela, coluna, definicao):
        existentes = {linha[1] for linha in con.execute(f'PRAGMA table_info("{tabela}")')}
        if coluna not in existentes:
            con.execute(f'ALTER TABLE "{tabela}" ADD COLUMN {coluna} {definicao}')

    @classmethod
    def _json_legado_existe(cls):
        return any(os.path.exists(cls.caminho(nome)) for nome in COLECOES)

    @classmethod
    def _importar_json_legado(cls, con):
        """Importa os dados antigos sem aplicar movimentações de estoque retroativas."""
        dados_por_tabela = {}
        for nome in COLECOES:
            caminho = cls.caminho(nome)
            try:
                with open(caminho, "r", encoding="utf-8") as arquivo:
                    dados = json.load(arquivo)
                dados_por_tabela[nome] = dados if isinstance(dados, list) else []
            except (OSError, json.JSONDecodeError):
                dados_por_tabela[nome] = []
        # Converte a referência textual antiga de venda para o ID do produto, quando possível.
        produtos = dados_por_tabela.get("produtos", [])
        for venda in dados_por_tabela.get("vendas", []):
            if not venda.get("produto_id"):
                produto = next((p for p in produtos if str(p.get("nome", "")).casefold() == str(venda.get("produto", "")).casefold()), None)
                if produto:
                    venda["produto_id"] = produto.get("id")
        # A ordem respeita as dependências das chaves estrangeiras.
        ordem = ["alunos", "professores", "produtos", "modalidades", "planos", "matriculas", "pagamentos", "frequencias", "vendas", "movimentacoes_estoque", "despesas", "fechamentos_caixa", "usuarios", "configuracoes"]
        for nome in ordem:
            for original in dados_por_tabela.get(nome, []):
                registro = dict(original)
                registro_id = registro.get("id")
                colunas = {"id": registro_id, "data_json": json.dumps(registro, ensure_ascii=False)}
                for campo, (tabela_ref, _) in RELACOES.get(nome, {}).items():
                    valor = registro.get(campo)
                    try:
                        valor = int(valor) if valor not in (None, "") else None
                    except (TypeError, ValueError):
                        valor = None
                    # Referências legadas inválidas ficam nulas na coluna SQL, mas o JSON histórico é preservado.
                    if valor is not None and not con.execute(f'SELECT 1 FROM "{tabela_ref}" WHERE id=?', (valor,)).fetchone():
                        valor = None
                    colunas[campo] = valor
                if nome == "produtos":
                    colunas["quantidade_num"] = cls._numero(registro.get("quantidade", 0))
                    colunas["estoque_minimo_num"] = cls._numero(registro.get("estoque_minimo", 0))
                nomes = list(colunas)
                valores = [colunas[n] for n in nomes]
                marcadores = ",".join("?" for _ in nomes)
                con.execute(f'INSERT OR IGNORE INTO "{nome}" ({",".join(nomes)}) VALUES ({marcadores})', valores)

    @staticmethod
    def _numero(valor):
        try:
            return float(str(valor or 0).replace(",", "."))
        except (TypeError, ValueError):
            return 0.0

    @classmethod
    @contextmanager
    def transacao(cls):
        """Agrupa várias operações em uma transação atômica."""
        con = cls._conectar()
        try:
            con.execute("BEGIN IMMEDIATE")
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    @classmethod
    def listar(cls, nome):
        cls.inicializar()
        if nome not in COLECOES:
            raise ValueError(f"Coleção desconhecida: {nome}")
        with cls._conectar() as con:
            linhas = con.execute(f'SELECT data_json FROM "{nome}" ORDER BY id').fetchall()
            return [json.loads(linha["data_json"]) for linha in linhas]

    @classmethod
    def obter(cls, nome, registro_id):
        return next((r for r in cls.listar(nome) if str(r.get("id")) == str(registro_id)), None)

    @classmethod
    def proximo_id(cls, nome):
        cls.inicializar()
        with cls._conectar() as con:
            return int(con.execute(f'SELECT COALESCE(MAX(id), 0) + 1 FROM "{nome}"').fetchone()[0])

    @classmethod
    def inserir(cls, nome, registro):
        cls.inicializar()
        if nome not in COLECOES:
            raise ValueError(f"Coleção desconhecida: {nome}")
        registro = dict(registro)
        with cls.transacao() as con:
            campos = {"data_json": json.dumps(registro, ensure_ascii=False)}
            for campo in RELACOES.get(nome, {}):
                valor = registro.get(campo)
                campos[campo] = int(valor) if valor not in (None, "") else None
            if nome == "produtos":
                campos["quantidade_num"] = cls._numero(registro.get("quantidade", 0))
                campos["estoque_minimo_num"] = cls._numero(registro.get("estoque_minimo", 0))
            nomes = list(campos)
            cur = con.execute(f'INSERT INTO "{nome}" ({",".join(nomes)}) VALUES ({",".join("?" for _ in nomes)})', [campos[n] for n in nomes])
            registro["id"] = cur.lastrowid
            con.execute(f'UPDATE "{nome}" SET data_json=? WHERE id=?', (json.dumps(registro, ensure_ascii=False), cur.lastrowid))
        return registro

    @classmethod
    def atualizar(cls, nome, registro_id, novos_dados):
        cls.inicializar()
        if nome not in COLECOES:
            raise ValueError(f"Coleção desconhecida: {nome}")
        novos_dados = dict(novos_dados)
        novos_dados["id"] = int(registro_id)
        campos = {"data_json": json.dumps(novos_dados, ensure_ascii=False)}
        for campo in RELACOES.get(nome, {}):
            valor = novos_dados.get(campo)
            campos[campo] = int(valor) if valor not in (None, "") else None
        if nome == "produtos":
            campos["quantidade_num"] = cls._numero(novos_dados.get("quantidade", 0))
            campos["estoque_minimo_num"] = cls._numero(novos_dados.get("estoque_minimo", 0))
        with cls.transacao() as con:
            nomes = list(campos)
            cur = con.execute(f'UPDATE "{nome}" SET {", ".join(n + "=?" for n in nomes)} WHERE id=?', [campos[n] for n in nomes] + [int(registro_id)])
            return cur.rowcount > 0

    @classmethod
    def excluir(cls, nome, registro_id):
        cls.inicializar()
        if nome not in COLECOES:
            raise ValueError(f"Coleção desconhecida: {nome}")
        with cls.transacao() as con:
            cur = con.execute(f'DELETE FROM "{nome}" WHERE id=?', (int(registro_id),))
            return cur.rowcount > 0


# Inicializa o banco assim que o módulo é importado, para que o restante do sistema possa usá-lo.
Persistencia.inicializar()
