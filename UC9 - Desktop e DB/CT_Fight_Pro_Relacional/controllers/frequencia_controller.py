# Importa date para trabalhar com datas e obter a data atual.
from datetime import date

# Importa a classe responsável por consultar, inserir e atualizar os dados persistidos.
from utils.persistencia import Persistencia
from utils.permissoes import exigir_permissao


# Cria a classe responsável por registrar e atualizar a frequência dos alunos.
class FrequenciaController:

    # Define o método que registra a presença ou a falta de um aluno.
    # aluno_id: identificador do aluno.
    # modalidade: atividade praticada, como Jiu-Jitsu, Muay Thai ou Boxe.
    # data_aula: data em que ocorreu a aula.
    # horario: horário da aula.
    # presente: indica se o aluno esteve presente; o padrão é True.
    # turma: identifica a turma do aluno; o padrão é uma string vazia.
    def registrar(self, aluno_id, modalidade, data_aula, horario, presente=True, turma=""):

        exigir_permissao("frequencias", "criar")

        # Normaliza a data antes da busca para que o registro existente seja encontrado
        # mesmo quando o campo foi deixado em branco e a data atual deve ser utilizada.
        data_aula = date.fromisoformat(data_aula or date.today().isoformat()).isoformat()

        # Procura o aluno na lista de alunos cadastrados.
        # Persistencia.listar("alunos") retorna os registros dos alunos.
        # A expressão str() converte os IDs para texto para permitir a comparação.
        # next() retorna o primeiro aluno encontrado ou None se não houver correspondência.
        aluno = next(
            (
                a for a in Persistencia.listar("alunos")
                if str(a.get("id")) == str(aluno_id)
            ),
            None
        )

        # Verifica se nenhum aluno foi encontrado.
        if not aluno:

            # Interrompe a execução e informa que o aluno não está cadastrado.
            raise ValueError("Aluno não encontrado.")

        # Procura um registro de frequência que já corresponda ao aluno,
        # à data da aula, ao horário e à modalidade.
        # Isso evita criar outro registro para a mesma combinação desses dados.
        existente = next(
            (
                f for f in Persistencia.listar("frequencias")

                # Confere se o ID do registro de frequência corresponde ao aluno informado.
                if str(f.get("aluno_id")) == str(aluno_id)

                # Confere se a data registrada é igual à data da aula informada.
                and f.get("data") == data_aula

                # Confere se o horário registrado é igual ao horário informado.
                and f.get("horario") == horario

                # Confere se a modalidade registrada é igual à modalidade informada.
                and f.get("modalidade") == modalidade
                and str(f.get("turma", "")) == str(turma or "")
            ),

            # Retorna None caso nenhum registro correspondente seja encontrado.
            None
        )

        # Cria um dicionário com os dados que serão salvos no registro de frequência.
        dados = {

            # Converte o ID do aluno para inteiro antes de armazená-lo.
            "aluno_id": int(aluno_id),

            # Obtém o nome do aluno; se não houver nome, utiliza texto vazio.
            "aluno_nome": aluno.get("nome", ""),

            # Armazena a modalidade da aula.
            "modalidade": modalidade,

            # Utiliza a data informada ou, se ela estiver vazia, a data atual.
            # isoformat() retorna a data no formato AAAA-MM-DD.
            "data": data_aula,

            # Armazena o horário da aula.
            "horario": horario,

            # Armazena o nome ou identificador da turma.
            "turma": turma,

            # Registra "Presente" quando presente for True.
            # Caso contrário, registra "Falta".
            "presenca": "Presente" if presente else "Falta"
        }

        # Verifica se já existe um registro de frequência correspondente.
        if existente:

            # Atualiza o registro existente utilizando seu ID.
            # Os dados anteriores são substituídos pelos dados informados.
            Persistencia.atualizar(
                "frequencias",
                existente["id"],
                dados
            )

            # Retorna o ID do registro que foi atualizado.
            return existente["id"]

        # Se não existir registro correspondente, cria um novo.
        # O método inserir() retorna o registro criado, e ["id"] obtém seu identificador.
        return Persistencia.inserir("frequencias", dados)["id"]