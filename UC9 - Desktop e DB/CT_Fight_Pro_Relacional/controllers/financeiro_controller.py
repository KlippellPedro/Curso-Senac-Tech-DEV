# Importa date para obter a data atual e trabalhar com datas.
from datetime import date

# Importa a classe responsável por consultar e salvar dados nos arquivos JSON.
from utils.persistencia import Persistencia

# Importa a função numero, que converte valores para números.
from utils.formatador import numero
from utils.permissoes import exigir_permissao


# Define a classe responsável pelas operações financeiras do sistema.
class FinanceiroController:

    # Define o método que calcula o resumo financeiro de um período.
    # inicio é a data inicial; se não for informada, utiliza o primeiro dia do mês atual.
    # fim é a data final; se não for informada, utiliza a data de hoje.
    def resumo(self, inicio=None, fim=None):
        # O resumo contém valores financeiros e fica restrito a quem tem acesso ao financeiro.
        exigir_permissao("financeiro", "financeiro")

        # Define a data inicial como o valor informado ou o primeiro dia do mês atual.
        # replace(day=1) altera o dia da data atual para o dia 1.
        # isoformat() converte a data para o formato AAAA-MM-DD.
        inicio = inicio or date.today().replace(day=1).isoformat()

        # Define a data final como o valor informado ou a data atual.
        fim = fim or date.today().isoformat()

        # Recupera todos os pagamentos cadastrados no arquivo pagamentos.json.
        pagamentos = Persistencia.listar("pagamentos")

        # Recupera todas as despesas cadastradas no arquivo despesas.json.
        despesas = Persistencia.listar("despesas")

        # Inicializa o total de recebimentos com zero.
        recebimentos = 0.0

        # Percorre todos os pagamentos cadastrados.
        for p in pagamentos:

            # Obtém a data de pagamento do registro.
            # Se o campo não existir, utiliza uma string vazia.
            data = p.get("data_pagamento", "")

            # Verifica se existe uma data e se ela está dentro do período selecionado.
            # A comparação funciona corretamente quando as datas estão no formato AAAA-MM-DD.
            if data and inicio <= data <= fim:

                # Converte o valor pago para número e soma aos recebimentos.
                recebimentos += numero(p.get("valor_pago"))

        # Calcula a soma das despesas pagas dentro do período informado.
        # d.get("valor_pago", d.get("valor", 0)) utiliza valor_pago quando a chave existe;
        # caso contrário, utiliza valor ou zero.
        # Apenas despesas com status "Pago" e data dentro do período são consideradas.
        despesas_pagas = sum(
            numero(d.get("valor_pago", d.get("valor", 0)))
            for d in despesas
            if d.get("status") == "Pago"
            and inicio <= d.get("data_pagamento", "") <= fim
        )

        # Calcula o valor total que ainda está pendente nos pagamentos.
        # Para cada pagamento não pago nem cancelado, subtrai o valor pago do valor total.
        # max(0, ...) impede que um saldo negativo seja somado como pendência.
        pendente = sum(
            max(0, numero(p.get("valor")) - numero(p.get("valor_pago")))
            for p in pagamentos
            if p.get("status") not in ("Pago", "Cancelado")
        )

        # Retorna um dicionário com os principais indicadores financeiros.
        return {

            # Informa a data inicial utilizada no cálculo.
            "inicio": inicio,

            # Informa a data final utilizada no cálculo.
            "fim": fim,

            # Retorna o total de recebimentos, arredondado para duas casas decimais.
            "recebimentos": round(recebimentos, 2),

            # Retorna o total de despesas pagas no período, com duas casas decimais.
            "despesas": round(despesas_pagas, 2),

            # Calcula o saldo do período subtraindo as despesas dos recebimentos.
            "saldo": round(recebimentos - despesas_pagas, 2),

            # Retorna o total de pagamentos pendentes.
            "pendente": round(pendente, 2),

            # Conta quantos alunos estão cadastrados no arquivo alunos.json.
            "alunos": len(Persistencia.listar("alunos")),

            # Conta quantas matrículas estão ativas.
            # Se o status não existir, considera a matrícula ativa por padrão.
            "matriculas": len([
                m for m in Persistencia.listar("matriculas")
                if m.get("status", "Ativa") == "Ativa"
            ])
        }

    # Define o método que organiza as movimentações financeiras de um período.
    # data_inicio representa o primeiro dia do período.
    # data_fim representa o último dia do período.
    def fluxo_caixa(self, data_inicio, data_fim):
        exigir_permissao("financeiro", "financeiro")

        # Cria uma lista vazia para armazenar as movimentações financeiras.
        linhas = []

        # Percorre todos os pagamentos cadastrados.
        for p in Persistencia.listar("pagamentos"):

            # Obtém a data do pagamento ou uma string vazia se não houver data.
            data = p.get("data_pagamento", "")

            # Converte o valor pago para número.
            valor = numero(p.get("valor_pago"))

            # Verifica se a data está no período e se o valor recebido é maior que zero.
            if data_inicio <= data <= data_fim and valor > 0:

                # Adiciona uma movimentação de receita à lista.
                linhas.append({

                    # Registra a data do recebimento.
                    "data": data,

                    # Identifica a movimentação como receita.
                    "tipo": "Receita",

                    # Obtém a descrição do pagamento ou utiliza texto vazio.
                    "descricao": p.get("descricao", ""),

                    # Classifica essa receita como mensalidade.
                    "categoria": "Mensalidade",

                    # Registra o valor recebido na coluna de entrada.
                    "entrada": valor,

                    # Define a saída como zero, pois se trata de uma receita.
                    "saida": 0.0
                })

        # Percorre todas as despesas cadastradas.
        for d in Persistencia.listar("despesas"):

            # Obtém a data do pagamento da despesa ou uma string vazia.
            data = d.get("data_pagamento", "")

            # Obtém o valor pago; se não existir, tenta utilizar o campo valor.
            # Se nenhum dos campos existir, utiliza zero.
            valor = numero(d.get("valor_pago", d.get("valor", 0)))

            # Verifica se a despesa está paga, dentro do período e possui valor positivo.
            if d.get("status") == "Pago" and data_inicio <= data <= data_fim and valor > 0:

                # Adiciona uma movimentação de despesa à lista.
                linhas.append({

                    # Registra a data do pagamento da despesa.
                    "data": data,

                    # Identifica a movimentação como despesa.
                    "tipo": "Despesa",

                    # Obtém a descrição da despesa ou utiliza texto vazio.
                    "descricao": d.get("descricao", ""),

                    # Obtém a categoria da despesa ou utiliza texto vazio.
                    "categoria": d.get("categoria", ""),

                    # Define a entrada como zero, pois se trata de uma despesa.
                    "entrada": 0.0,

                    # Registra o valor pago na coluna de saída.
                    "saida": valor
                })

        # Ordena as movimentações por data e, em caso de empate, pelo tipo.
        # A ordenação é crescente: datas mais antigas aparecem primeiro.
        return sorted(linhas, key=lambda item: (item["data"], item["tipo"]))

    # Define o método responsável por calcular e registrar o fechamento do caixa.
    # data_caixa é o dia que será fechado.
    # saldo_inicial é o valor disponível no início do dia, com padrão zero.
    def fechar_caixa(self, data_caixa, saldo_inicial=0):
        exigir_permissao("financeiro", "financeiro")

        # Obtém as movimentações financeiras somente da data informada.
        linhas = self.fluxo_caixa(data_caixa, data_caixa)

        # Soma todas as entradas registradas nas movimentações do dia.
        entradas = sum(l["entrada"] for l in linhas)

        # Soma todas as saídas registradas nas movimentações do dia.
        saidas = sum(l["saida"] for l in linhas)

        # Cria um dicionário com os dados do fechamento diário.
        fechamento = {

            # Armazena a data do fechamento.
            "data": data_caixa,

            # Converte o saldo inicial para número decimal do tipo float.
            "saldo_inicial": float(saldo_inicial),

            # Armazena o total de entradas, arredondado para duas casas decimais.
            "entradas": round(entradas, 2),

            # Armazena o total de saídas, arredondado para duas casas decimais.
            "saidas": round(saidas, 2),

            # Calcula o saldo final: saldo inicial + entradas - saídas.
            # O resultado é arredondado para duas casas decimais.
            "saldo_final": round(float(saldo_inicial) + entradas - saidas, 2)
        }

        # Recupera os fechamentos de caixa já registrados.
        existentes = Persistencia.listar("fechamentos_caixa")

        # Procura um fechamento cuja data seja igual à data informada.
        # next() retorna o primeiro resultado encontrado.
        # Se não houver nenhum resultado, retorna None.
        anterior = next(
            (
                f for f in existentes
                if f.get("data") == data_caixa
            ),
            None
        )

        # Verifica se já existe um fechamento para essa data.
        if anterior:

            # Atualiza o fechamento existente usando o ID do registro encontrado.
            Persistencia.atualizar(
                "fechamentos_caixa",
                anterior["id"],
                fechamento
            )

        # Executa este bloco quando ainda não existe fechamento para a data.
        else:

            # Insere um novo fechamento no arquivo de dados.
            Persistencia.inserir("fechamentos_caixa", fechamento)

        # Retorna os dados calculados do fechamento para quem chamou o método.
        return fechamento