"""Relatórios gerenciais calculados a partir dos registros persistidos."""
from datetime import date, timedelta
from utils.persistencia import Persistencia
from utils.formatador import numero
from utils.permissoes import exigir_permissao


class RelatorioController:
    def _autorizar(self):
        exigir_permissao("relatorios", "relatorios")

    def inadimplencia(self):
        self._autorizar()
        hoje = date.today()
        alunos = {str(a.get("id")): a.get("nome", "") for a in Persistencia.listar("alunos")}
        resultado = []
        for p in Persistencia.listar("pagamentos"):
            if str(p.get("status", "")).casefold() == "cancelado":
                continue
            saldo = round(max(0, numero(p.get("valor")) - numero(p.get("valor_pago"))), 2)
            if saldo <= 0:
                continue
            try:
                vencimento = date.fromisoformat(str(p.get("vencimento", "")))
            except ValueError:
                continue
            if vencimento < hoje:
                resultado.append({"aluno_nome": p.get("aluno_nome") or alunos.get(str(p.get("aluno_id")), ""),
                    "descricao": p.get("descricao", ""), "vencimento": vencimento.isoformat(),
                    "valor": numero(p.get("valor")), "valor_pago": numero(p.get("valor_pago")),
                    "saldo": saldo, "dias_atraso": (hoje - vencimento).days})
        return sorted(resultado, key=lambda r: r["dias_atraso"], reverse=True)

    def vencimentos_proximos(self, dias=7):
        self._autorizar()
        hoje = date.today()
        limite = hoje + timedelta(days=max(0, int(dias)))
        alunos = {str(a.get("id")): a.get("nome", "") for a in Persistencia.listar("alunos")}
        resultado = []
        for p in Persistencia.listar("pagamentos"):
            if str(p.get("status", "")).casefold() in ("cancelado", "pago"):
                continue
            saldo = round(max(0, numero(p.get("valor")) - numero(p.get("valor_pago"))), 2)
            try:
                vencimento = date.fromisoformat(str(p.get("vencimento", "")))
            except ValueError:
                continue
            if hoje <= vencimento <= limite and saldo > 0:
                resultado.append({"aluno_nome": p.get("aluno_nome") or alunos.get(str(p.get("aluno_id")), ""),
                    "descricao": p.get("descricao", ""), "vencimento": vencimento.isoformat(),
                    "valor": numero(p.get("valor")), "valor_pago": numero(p.get("valor_pago")),
                    "saldo": saldo, "status": p.get("status", "Pendente")})
        return sorted(resultado, key=lambda r: r["vencimento"])

    def frequencia_por_modalidade(self):
        self._autorizar()
        agrupados = {}
        for item in Persistencia.listar("frequencias"):
            modalidade = item.get("modalidade") or "Não informada"
            grupo = agrupados.setdefault(modalidade, {"modalidade": modalidade, "aulas_registradas": 0, "presencas": 0, "faltas": 0})
            grupo["aulas_registradas"] += 1
            presente = str(item.get("presenca", "")).strip().casefold() in ("presente", "true", "1", "sim")
            grupo["presencas" if presente else "faltas"] += 1
        resultado = []
        for grupo in agrupados.values():
            total = grupo["aulas_registradas"]
            grupo["percentual_presenca"] = round(grupo["presencas"] * 100 / total, 2) if total else 0
            resultado.append(grupo)
        return sorted(resultado, key=lambda r: r["modalidade"].casefold())
