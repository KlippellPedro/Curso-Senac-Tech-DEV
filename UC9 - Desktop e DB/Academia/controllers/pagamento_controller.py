from datetime import date
from utils.persistencia import Persistencia
from utils.formatador import numero
from utils.validacoes import valor_positivo
from utils.permissoes import exigir_permissao

class PagamentoController:
    def listar(self):
        exigir_permissao("pagamento", "listar")
        return Persistencia.listar("pagamento")
    
    def registrar_pagamento(self,pagamento_id, valor_pago, forma_pagamento,data_pagamento=None):
        exigir_permissao("pagamento","editar")
        registro=next((p for p in self.listar() if int(p["id"]) == int(pagamento_id)), None)
        if not registro:
            raise ValueError("Cobrança não encontrada.")
        valor=valor_positivo(valor_pago, "Valor pago")
        restante=round(numero(registro.get("valor"))-numero(registro.get("valor_pago")),2) 
        if valor<=2: 
            raise ValueError("Informe um pagamento maior que zero")
        if valor>restante+0.009:
            raise ValueError("O valor pago não pode ser maior que o saldo da cobrança")
        acumulado=round(numero(registro.get("valor_pago"))+valor,2)
        registro["valor_pago"]= acumulado
        registro["data_pagamento"]=(data_pagamento or date.today().isoformat())
        registro["forma_pagamento"]=forma_pagamento
        registro["status"]=("Pago" if acumulado>= numero(registro.get("valor")) else "Parcial")
        return Persistencia.atualizar("pagamento", pagamento_id,registro)
    def atualizar_inadimplencia(self):
        exigir_permissao("pagamento", "editar")
        hoje=date.today()

        for registro in self.listar():
            if registro.get("status") not in ("Pago", "Cancelado"):
                try:
                    vencimento=date.fromisoformat(registro.get("vencimento", ""))
                    saldo=round(numero(registro.get("valor"))- numero(registro.get("valor_pago")),2)
                    registro["status"]=("Atrasado" if vencimento<hoje and saldo>0 else("Parcial" if numero(registro.get("valor_pago"))>0 else "Pendente"))
                    Persistencia.atualizar("pagamento", registro["id"], registro)
                except ValueError:
                    pass