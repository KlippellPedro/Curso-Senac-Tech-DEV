"""Consultas consolidadas para a ficha completa do aluno."""
from utils.persistencia import Persistencia
from utils.permissoes import exigir_permissao


class AlunoController:
    def ficha_completa(self, aluno_id):
        exigir_permissao("ficha_completa", "listar")
        aluno = Persistencia.obter("alunos", aluno_id)
        if not aluno:
            raise ValueError("Aluno não encontrado.")
        matriculas = [m for m in Persistencia.listar("matriculas") if str(m.get("aluno_id")) == str(aluno_id)]
        pagamentos = [p for p in Persistencia.listar("pagamentos") if str(p.get("aluno_id")) == str(aluno_id)]
        frequencias = [f for f in Persistencia.listar("frequencias") if str(f.get("aluno_id")) == str(aluno_id)]
        ativas = [m for m in matriculas if str(m.get("status", "")).casefold() in ("ativa", "ativo")]
        return {"aluno": aluno, "matricula_atual": sorted(ativas, key=lambda x: x.get("data_inicio", ""), reverse=True)[0] if ativas else None,
                "matriculas": sorted(matriculas, key=lambda x: x.get("data_inicio", ""), reverse=True),
                "pagamentos": sorted(pagamentos, key=lambda x: x.get("vencimento", ""), reverse=True),
                "frequencias": sorted(frequencias, key=lambda x: x.get("data", ""), reverse=True)}
