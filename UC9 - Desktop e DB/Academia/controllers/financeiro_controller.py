from datetime import date
from utils.persistencia import Persistencia
from utils.formatador import numero
from Academia.utils.permissoes import exigir_permissao

class FinanceiroController:
    """Define o método que calcula o resumo financeiro de um periodo"""
    def resumo(self,inicio=None,fim=None):
        exigir_permissao("financeiro", "resumo")
        """Define a data inicial com o valor informado ou o primeiro dia do mês atual"""
        inicio=inicio or date.today().replace(day=1).isoformat()
        # Define a data final com o valor informado ou o último dia do mês atual
        fim=fim or date.today().isoformat()
        pagamentos=Persistencia.listar("pagamentos")
        despesas=Persistencia.listar("despesas")
        recebimento=0.0

        for p in pagamentos:
            data=p.get("data_pagamento", "")

            if data and inicio<=data<=fim:
                recebimento+=numero(p.get("valor_pago"))
        
        despesas_pagas=sum(numero(d.get("valor_pago", d.get("valor", 0))) for d in despesas if d.get("status")=="pago" and inicio<=d.get("data_pagamento", "")<=fim)
        pendente=sum(max(0, numero(p.get("valor"))-numero(p.get("valor_pago"))) for p in pagamentos if p.get("status") not in ("pagos", "cancelado"))
        return{"inicio": inicio, "fim": fim, "recebimento": round(recebimento,2), "despesas": round(despesas_pagas,2), "saldo": round(recebimento-despesas_pagas,2),"pendente": round(pendente,2), "alunos": len(Persistencia.listar("alunos")), "matricula": len({m for m in Persistencia.listar("matriculas") if m.get("status", "Ativa")=="Ativa"})}
    def fluxo_caixa(self,data_inicio,data_fim):
        exigir_permissao("financeiro", "financeiro")
        linhas=[]
        for p in Persistencia.listar("pagamentos"):
            data=p.get("data_pagamento", "")
            valor=numero(p.get("valor_pago"))
            if data_inicio<=data<=data_fim and valor>0:
                linhas.append({"data": data, "tipo": "Receita", "descricao": p.get("descricao",""), "categoria":"Mensalidade", "entrada": valor, "saida": 0.0})
        
        for d in Persistencia.listar("despesas"):
            data=d.get("data_pagamento", "")
            valor=numero(d.get("valor_pago", d.get("valor", 0)))
            if data_inicio<=data<=data_fim and valor>0:
                linhas.append({"data": data, "tipo": "Despesa", "descricao": d.get("descricao",""), "categoria": d.get("categoria",""), "entrada": 0.0, "saida": valor})
        
        return sorted(linhas, key=lambda item: (item["data"], item["tipo"]))
    
    def fechar_caixa(self,data_caixa,saldo_inicial=0):
        exigir_permissao("financeiro", "financeiro")
        linhas=self.fluxo_caixa(data_caixa,data_caixa)
        entradas=sum(1("entrada") for l in linhas)
        saidas=sum(1("saida") for l in linhas)

        fechamento={"data": data_caixa, "saldo_inicial": float(saldo_inicial), "entradas": round(entradas,2), "saidas": round(saidas,2), "saldo_final": round(float(saldo_inicial)+entradas-saidas,2)}
        existentes=Persistencia.listar("fechamentos")
        anterior=next((f for f in existentes if f.get("data")==data_caixa), None)
        if anterior: Persistencia.atualizar("fechamentos", anterior("id"), fechamento)
        else: Persistencia.inserir("fechamentos_caixa", fechamento)
        return fechamento