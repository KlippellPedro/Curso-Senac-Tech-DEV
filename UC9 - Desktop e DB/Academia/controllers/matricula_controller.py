from datetime import date,timedelta
from utils.persistencia import Persistencia
from utils.validacoes import campo_obrigatorio,valor_positivo
from utils.permissoes import exigir_permissao

class MatriculaController:
    def criar(self,dados):
        exigir_permissao("matriculas","criar")
        campo_obrigatorio(dados.get("aluno_id"), "Aluno")
        campo_obrigatorio(dados.get("plano_id"), "Plano")
        aluno=self._buscar("alunos", dados["aluno_id"])
        plano=self._buscar("planos", dados["plano_id"])
        if not aluno:
            raise ValueError("Aluno não encontrado")
        
        if not plano:
            raise ValueError("Plano não encontrado")
        
        inicio=date.fromisoformat(
            dados.get("data_inicio") or date.today(). isoformat()
        )
        duracao=int(plano.get("duracao_dias") or 30)
        fim =inicio+timedelta(days=max(duracao,1))

        import json
        matricula={
            "aluno_id": int(aluno["id"]),
            "aluno_nome": aluno["nome"],
            "plano_id": int(plano["id"]),
            "plano_nome": plano["nome"],
            "modalidade": plano.get("modalidade", ""),
            "data_inicio": inicio.isoformat(),
            "data_fim": fim.isoformat(),
            "valor_plano": valor_positivo(plano.get("valor",0), "Valor do plano"),
            "status": "Ativa",
        }
        valor=round(float(plano.get("valor",0)),2)
        with Persistencia.transacao() as con:
            cursor=con.execute("INSERT INTO matriculas (data_json, aluno_id, plano_id) VALUES (?,?,?)", (json.dumps(matricula, ensure_ascii=False), matricula["aluno_id"], matricula["plano_id"]))
            matricula["id"]= cursor.lastrowid
            con.execute("UPDATE matriculas SET data_json=? WHARE id=?", (json.dumps(matricula, ensure_ascii=False), matricula["id"]))
            pagamento={
                "matricula_id": matricula["id"],
                "aluno_id": matricula["aluno_id"],
                "aluno_nome": matricula["aluno_nome"],
                "descricao": f"Mensalidade - {matricula['plano_nome']}",
                "valor": valor,"valor_pago": 0.0,
                "vencimento": inicio.isoformat(), "data_pagamento": "",
                "forma_pagamento": "","status":"Pendente",
                }
            cursor_pagamento=con.execute("INSERT INTO pagamentos (data_json, matricula_id, aluno_id) VALUES (?,?,?)", (json.dumps(pagamento, ensure_ascii=False), matricula["id"], matricula["aluno_id"]))
            pagamento["id"]= cursor_pagamento.lastrowid
            con.execute("UPDATE pagamento SET data_json=? WHARE id=?", (json.dumps(pagamento, ensure_ascii=False),pagamento["id"]))
        return matricula
    def gerar_mensalidade(self,matricula,vencimento,valor):
        exigir_permissao("pagamento","criar")
        return Persistencia.inserir("pagamentos",{
            "matricula_id":matricula["id"],
            "aluno_id": matricula["aluno_id"],
            "aluno_nome": matricula["aluno_nome"],
            "descricao": f"Mensalidade - {matricula['plano_nome']}",
            "valor": round(float(valor), 2),
            "valor_pago":0.0,
            "vencimento": vencimento,
            "data_pagamento":"",
            "forma_pagamento":"",
            "status": "Pendente"
        })
    @staticmethod
    def _buscar(arquivo, registro_id):
        try:
            alvo=int(registro_id)
        except (TypeError,ValueError):
            return None
        
        return next((r for r in Persistencia.listar(arquivo) if int(r.get("id", 0))==alvo), None)
    