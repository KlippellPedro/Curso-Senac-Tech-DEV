# Importa date para trabalhar com datas e obter a data atual.
# Importa timedelta para calcular a data de término da matrícula.
from datetime import date, timedelta

# Importa a classe responsável por consultar e armazenar os dados do sistema.
from utils.persistencia import Persistencia

# Importa funções que verificam campos obrigatórios e valores positivos.
from utils.validacoes import campo_obrigatorio, valor_positivo
from utils.permissoes import exigir_permissao


# Define a classe responsável pelas operações relacionadas às matrículas.
class MatriculaController:

    # Define o método responsável por criar uma nova matrícula.
    # O parâmetro dados recebe um dicionário com as informações da matrícula.
    def criar(self, dados):
        exigir_permissao("matriculas", "criar")

        # Verifica se o ID do aluno foi informado.
        # Se estiver vazio ou inválido conforme a função de validação,
        # poderá ser gerado um erro.
        campo_obrigatorio(dados.get("aluno_id"), "Aluno")

        # Verifica se o ID do plano foi informado.
        campo_obrigatorio(dados.get("plano_id"), "Plano")

        # Busca o aluno cadastrado usando o ID recebido.
        aluno = self._buscar("alunos", dados["aluno_id"])

        # Busca o plano selecionado usando o ID recebido.
        plano = self._buscar("planos", dados["plano_id"])

        # Verifica se o aluno foi encontrado no armazenamento.
        if not aluno:

            # Interrompe a criação da matrícula e informa que o aluno não existe.
            raise ValueError("Aluno não encontrado.")

        # Verifica se o plano foi encontrado no armazenamento.
        if not plano:

            # Interrompe a criação da matrícula e informa que o plano não existe.
            raise ValueError("Plano não encontrado.")

        # Obtém a data de início informada.
        # Se nenhuma data for informada, utiliza a data atual.
        # fromisoformat() converte uma string no formato AAAA-MM-DD em uma data.
        inicio = date.fromisoformat(
            dados.get("data_inicio") or date.today().isoformat()
        )

        # Obtém a duração do plano em dias.
        # Se a duração não estiver definida ou for um valor considerado falso,
        # utiliza 30 dias como padrão.
        # int() converte o valor para número inteiro.
        duracao = int(plano.get("duracao_dias") or 30)

        # Calcula a data de término da matrícula.
        # max(duracao, 1) garante que o cálculo utilize pelo menos um dia.
        # timedelta(days=...) representa a quantidade de dias a adicionar.
        fim = inicio + timedelta(days=max(duracao, 1))

        # Monta os dados da matrícula e da primeira cobrança antes de gravar.
        # As duas inserções serão realizadas na mesma transação para evitar
        # uma matrícula sem cobrança (ou uma cobrança sem matrícula).
        import json
        matricula = {
            "aluno_id": int(aluno["id"]),
            "aluno_nome": aluno["nome"],
            "plano_id": int(plano["id"]),
            "plano_nome": plano["nome"],
            "modalidade": plano.get("modalidade", ""),
            "data_inicio": inicio.isoformat(),
            "data_fim": fim.isoformat(),
            "valor_plano": valor_positivo(plano.get("valor", 0), "Valor do plano"),
            "status": "Ativa",
        }
        valor = round(float(plano.get("valor", 0)), 2)
        with Persistencia.transacao() as con:
            cursor = con.execute(
                "INSERT INTO matriculas (data_json, aluno_id, plano_id) VALUES (?, ?, ?)",
                (json.dumps(matricula, ensure_ascii=False), matricula["aluno_id"], matricula["plano_id"])
            )
            matricula["id"] = cursor.lastrowid
            con.execute("UPDATE matriculas SET data_json=? WHERE id=?",
                        (json.dumps(matricula, ensure_ascii=False), matricula["id"]))
            pagamento = {
                "matricula_id": matricula["id"],
                "aluno_id": matricula["aluno_id"],
                "aluno_nome": matricula["aluno_nome"],
                "descricao": f"Mensalidade - {matricula['plano_nome']}",
                "valor": valor, "valor_pago": 0.0,
                "vencimento": inicio.isoformat(), "data_pagamento": "",
                "forma_pagamento": "", "status": "Pendente",
            }
            cursor_pagamento = con.execute(
                "INSERT INTO pagamentos (data_json, matricula_id, aluno_id) VALUES (?, ?, ?)",
                (json.dumps(pagamento, ensure_ascii=False), matricula["id"], matricula["aluno_id"])
            )
            pagamento["id"] = cursor_pagamento.lastrowid
            con.execute("UPDATE pagamentos SET data_json=? WHERE id=?",
                        (json.dumps(pagamento, ensure_ascii=False), pagamento["id"]))
        return matricula

    # Define o método responsável por gerar a primeira mensalidade.
    # matricula: dicionário com os dados da matrícula criada.
    # vencimento: data de vencimento da cobrança.
    # valor: valor financeiro da mensalidade.
    def gerar_mensalidade(self, matricula, vencimento, valor):
        exigir_permissao("pagamentos", "criar")

        # Insere uma nova cobrança na coleção "pagamentos".
        # O comentário original indica que as próximas cobranças podem ser
        # geradas posteriormente pelo módulo financeiro.
        return Persistencia.inserir("pagamentos", {

            # Vincula a cobrança ao ID da matrícula.
            "matricula_id": matricula["id"],

            # Vincula a cobrança ao ID do aluno.
            "aluno_id": matricula["aluno_id"],

            # Armazena o nome do aluno para facilitar a consulta financeira.
            "aluno_nome": matricula["aluno_nome"],

            # Monta a descrição da cobrança utilizando o nome do plano.
            # A f-string permite inserir o valor de plano_nome no texto.
            "descricao": f"Mensalidade - {matricula['plano_nome']}",

            # Converte o valor para número decimal e arredonda para duas casas.
            "valor": round(float(valor), 2),

            # Define o valor já pago como zero, pois a cobrança ainda não foi quitada.
            "valor_pago": 0.0,

            # Armazena a data de vencimento da cobrança.
            "vencimento": vencimento,

            # Inicializa a data de pagamento vazia, pois ainda não houve pagamento.
            "data_pagamento": "",

            # Inicializa a forma de pagamento vazia.
            "forma_pagamento": "",

            # Define o status inicial da cobrança como pendente.
            "status": "Pendente"
        })

    # Define um método estático auxiliar para buscar registros.
    # O decorator @staticmethod permite chamar o método sem criar uma instância
    # da classe e indica que ele não utiliza o parâmetro self.
    @staticmethod
    def _buscar(arquivo, registro_id):

        # Tenta converter o ID recebido para um número inteiro.
        try:

            # Converte o identificador para inteiro para facilitar a comparação.
            alvo = int(registro_id)

        # Captura erros caso o ID seja None ou não possa ser convertido para inteiro.
        except (TypeError, ValueError):

            # Retorna None para indicar que o identificador não é válido.
            return None

        # Percorre os registros do arquivo ou coleção informada.
        # r representa cada registro encontrado.
        # int(r.get("id", 0)) obtém o ID do registro e o converte para inteiro.
        # Se o campo "id" não existir, utiliza 0 como valor padrão.
        # next() retorna o primeiro registro cujo ID corresponda ao ID procurado.
        # Se nenhum registro corresponder, retorna None.
        return next(
            (
                r for r in Persistencia.listar(arquivo)
                if int(r.get("id", 0)) == alvo
            ),
            None
        )