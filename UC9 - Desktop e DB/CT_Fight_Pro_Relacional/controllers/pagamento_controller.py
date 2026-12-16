# Importa date para trabalhar com datas e obter a data atual.
from datetime import date

# Importa a classe responsável por consultar e atualizar os dados armazenados.
from utils.persistencia import Persistencia

# Importa a função numero, utilizada para converter valores em números.
from utils.formatador import numero

# Importa a função que valida valores financeiros positivos.
from utils.validacoes import valor_positivo
from utils.permissoes import exigir_permissao


# Define a classe responsável por gerenciar os pagamentos do sistema.
class PagamentoController:

    # Define o método que retorna todos os pagamentos cadastrados.
    def listar(self):
        exigir_permissao("pagamentos", "listar")

        # Busca e retorna os registros armazenados na coleção "pagamentos".
        return Persistencia.listar("pagamentos")

    # Define o método responsável por registrar um pagamento.
    # pagamento_id: identificador da cobrança que será paga.
    # valor_pago: valor que o cliente está pagando neste momento.
    # forma_pagamento: meio utilizado, como Pix, dinheiro ou cartão.
    # data_pagamento: data do pagamento; se não for informada, utiliza a data atual.
    def registrar_pagamento(
        self,
        pagamento_id,
        valor_pago,
        forma_pagamento,
        data_pagamento=None
    ):

        exigir_permissao("pagamentos", "editar")

        # Procura a cobrança pelo ID informado.
        # self.listar() retorna todos os pagamentos cadastrados.
        # A expressão int() converte os IDs para inteiros antes da comparação.
        # next() retorna o primeiro registro correspondente ou None se não encontrar.
        registro = next(
            (
                p for p in self.listar()
                if int(p["id"]) == int(pagamento_id)
            ),
            None
        )

        # Verifica se a cobrança foi encontrada.
        if not registro:

            # Interrompe a operação e informa que a cobrança não existe.
            raise ValueError("Cobrança não encontrada.")

        # Valida o valor informado e obtém o valor convertido.
        # O segundo argumento identifica o campo para a mensagem de validação.
        valor = valor_positivo(valor_pago, "Valor pago")

        # Calcula o saldo restante da cobrança.
        # numero() converte os valores armazenados para números.
        # O resultado é arredondado para duas casas decimais.
        restante = round(
            numero(registro.get("valor"))
            - numero(registro.get("valor_pago")),
            2
        )

        # Verifica se o valor do pagamento é menor ou igual a zero.
        if valor <= 0:

            # Impede o registro de um pagamento com valor inválido.
            raise ValueError("Informe um pagamento maior que zero.")

        # Verifica se o pagamento ultrapassa o saldo restante.
        # A tolerância de 0.009 ajuda a lidar com pequenas diferenças
        # de precisão numérica decorrentes de cálculos com valores decimais.
        if valor > restante + 0.009:

            # Impede que o pagamento registrado ultrapasse o saldo da cobrança.
            raise ValueError(
                "O valor pago não pode ser maior que o saldo da cobrança."
            )

        # Soma o valor do pagamento atual ao total já pago.
        # O resultado é arredondado para duas casas decimais.
        acumulado = round(
            numero(registro.get("valor_pago")) + valor,
            2
        )

        # Atualiza o total pago na cobrança.
        registro["valor_pago"] = acumulado

        # Registra a data informada ou utiliza a data atual.
        # isoformat() retorna a data no formato AAAA-MM-DD.
        registro["data_pagamento"] = (
            data_pagamento or date.today().isoformat()
        )

        # Armazena a forma de pagamento informada.
        registro["forma_pagamento"] = forma_pagamento

        # Atualiza o status da cobrança.
        # Se o total pago for igual ou superior ao valor da cobrança,
        # o status será "Pago".
        # Caso contrário, será "Parcial".
        registro["status"] = (
            "Pago"
            if acumulado >= numero(registro.get("valor"))
            else "Parcial"
        )

        # Atualiza o registro de pagamento no armazenamento.
        # Retorna o resultado fornecido pelo método atualizar().
        return Persistencia.atualizar(
            "pagamentos",
            pagamento_id,
            registro
        )

    # Define o método responsável por atualizar os status de inadimplência.
    def atualizar_inadimplencia(self):
        exigir_permissao("pagamentos", "editar")

        # Obtém a data atual para comparar com as datas de vencimento.
        hoje = date.today()

        # Percorre todos os registros de pagamentos cadastrados.
        for registro in self.listar():

            # Ignora cobranças que já estão pagas ou canceladas.
            # Os demais registros poderão ter seus status recalculados.
            if registro.get("status") not in ("Pago", "Cancelado"):

                # Inicia um bloco para tratar possíveis erros de conversão de datas.
                try:

                    # Converte a data de vencimento armazenada em texto para um objeto date.
                    # Se o campo não existir, utiliza uma string vazia.
                    vencimento = date.fromisoformat(
                        registro.get("vencimento", "")
                    )

                    # Calcula o saldo ainda devido.
                    # Subtrai o total pago do valor original da cobrança.
                    # Arredonda o resultado para duas casas decimais.
                    saldo = round(
                        numero(registro.get("valor"))
                        - numero(registro.get("valor_pago")),
                        2
                    )

                    # Define o status da cobrança com base no vencimento e nos pagamentos.
                    # Se o vencimento já passou e ainda existe saldo, marca como "Atrasado".
                    # Caso contrário, se houver algum valor pago, marca como "Parcial".
                    # Se nada foi pago, mantém ou define o status como "Pendente".
                    registro["status"] = (
                        "Atrasado"
                        if vencimento < hoje and saldo > 0
                        else (
                            "Parcial"
                            if numero(registro.get("valor_pago")) > 0
                            else "Pendente"
                        )
                    )

                    # Salva o registro com o status atualizado.
                    Persistencia.atualizar(
                        "pagamentos",
                        registro["id"],
                        registro
                    )

                # Captura erros ValueError, como uma data de vencimento inválida.
                except ValueError:

                    # Ignora o registro que apresentou erro e continua o processamento.
                    # O status desse registro não é atualizado nesta tentativa.
                    pass