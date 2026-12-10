from datetime import date
from utils.persistencia import Persistencia
from Academia.utils.permissoes import exigir_permissao

class FrequenciaController:
    def registrar(self,aluno_id,modalidade,data_aula,horario, presente=True,turma=""):
        exigir_permissao("frequencia", "criar")
        data_aula=date.fromisoformat(data_aula or date.today().isoformat()).isoformat()
        aluno=((a for a in Persistencia.listar("alunos") if a.get("id")==aluno_id), None)
        if not aluno:
            raise ValueError(f"Aluno com ID {aluno_id} não encontrado.")
        existente=next(
            (f for f in Persistencia.listar("frequencias") 
            if str(f.get("aluno_id"))==str(aluno_id) 
            and f.get("data")==data_aula 
            and f.get("horario")==horario 
            and f.get("modalidade")==modalidade 
            and str(f.get("turma",""))== str(turma or "")
            ),
            None
        )
        dados={
            "aluno_id": int(aluno_id),
            "aluno_nome": aluno.get("nome", ""),
            "modalidade": modalidade,
            "data": data_aula,
            "horario":horario,
            "turma": turma,
            "presenca": "Presente" if presente else "False"
        }
        if existente:
            Persistencia.atualizar("frequencias",existente["id"],dados) 
            return existente["id"]
        
        return Persistencia.inserir("frequencias", dados)["id"]