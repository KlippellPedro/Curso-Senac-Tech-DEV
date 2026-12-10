from datetime import date
from utils.persistencia import Persistencia
from Academia.utils.permissoes import exigir_permissao
from utils.formatador import numero

class VendaController:
    def listar(self):
        """Lista todas as vendas registradas."""
        exigir_permissao("vendas", "listar")
        return Persistencia.listar("vendas")
    
    def registrar(self,dados):
        exigir_permissao("vendas", "criar")
        dados=dict(dados)
        produto_nome=str(dados.get("produto", "")).strip()
        produto=next((p for p in Persistencia.listar("produtos") if p.get("nome", "").casefold()==produto_nome.casefold()), None)
        if not produto:
            raise ValueError(f"Produto '{produto_nome}' não encontrado.")
        try:
            quantidade=int(dados.get("quantidade", 0))
        except (TypeError, ValueError):
            raise ValueError("A quantidade deve ser um número inteiro positivo.")
        if quantidade <= 0:
            raise ValueError("A quantidade deve ser um número inteiro positivo.")
        estoque_atual=int(float(str(produto.get("quantidade", 0)).replace(",", ".")))
        if quantidade>estoque_atual:
            raise ValueError(f"Quantidade insuficiente em estoque. Estoque atual: {numero(estoque_atual)}")
        preco=numero(produto.get("preco_venda", 0))
        valor=round(preco*quantidade, 2)
        dados.update({"procuto": produto.get("nome"), "produto_id": int(produto["id"]),
                      "quantidade": quantidade, "valor_total": valor, 
                      "data": dados.get("data") or date.today(). isoformat()})
        with Persistencia.transacao() as con:
            estoque_novo=estoque_atual-quantidade
            produto["quantidade"]=estoque_novo
            con.execute("UPDATE produtos SET quantidade_num=?, data_json=? WHERE id=?", (float(estoque_novo), __import__("json").dumps(produto, ensure_ascii=False), int(produto["id"])))
            nomes=["data_json", "produto_id"]
            venda_json=__import__("json").dumps(dados, ensure_ascii=False)
            cur=con.execute(f"INSERT INTO vendas (data_json, produto_id) VALUES (?, ?)", (venda_json, int(produto["id"])))
            dados["id"]=cur.lastrowid
            con.execute("UPDATE vendas SET data_json=? WHERE id=?", (__import__("json").dumps(dados, ensure_ascii=False), cur.lastrowid))
            movimento={"produto_id": int(produto["id"]), "produto": produto["nome"], "tipo": "Saida por venda", "quantidade": quantidade, "saldo_apos": estoque_novo, "data": dados["data"], "venda_id": cur.lastrowid, "observacao": "Baixa automática da venda"}
            con.execute("INSERT INTO movimentos (data_json, produto_id, venda_id) VALUES (?, ?, ?)", (__import__("json").dumps(movimento, ensure_ascii=False), int(produto["id"]), cur.lastrowid))
            movimento["id"]=con.execute("SELECT last_insert_rowid()").fetchone()[0]
            con.execute("UPDATE movimentos SET data_json=? WHERE id=?", (__import__("json").dumps(movimento, ensure_ascii=False), movimento["id"]))
        return dados
    
    def excluir(self,venda_id):
        exigir_permissao("vendas", "excluir")
        venda=Persistencia.obter("vendas", venda_id)
        if not venda:
            return False
        produto=Persistencia.obter("produtos", venda.get("produto_id"))
        if not produto:
            raise ValueError(f"Produto associado à venda não encontrado.")
        with Persistencia.transacao() as con:
            qtd= int(float(str(venda.get("quantidade", 0)).replace(",", ".")))
            saldo=int(float(str(produto.get("quantidade", 0)).replace(",", "."))) + qtd
            produto["quantidade"]=saldo
            con.execute("UPDATE produtos SET quantidade_num=?, data_json=? WHERE id=?", (float(saldo), __import__("json").dumps(produto, ensure_ascii=False), int(produto["id"])))
            con.execute("DELETE  FROM movimentacoes_estoque WHERE venda_id=?", (int(venda_id),))
            con.execute("DELETE  FROM vendas WHERE id=?", (id(venda_id),))
        return True
        