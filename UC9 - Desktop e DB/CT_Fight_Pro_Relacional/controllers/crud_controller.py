# Importa a classe Persistencia, responsável por manipular os dados armazenados em arquivos JSON.
from utils.persistencia import Persistencia

# Importa a função que verifica se os campos obrigatórios foram preenchidos.
from utils.validacoes import campo_obrigatorio
from utils.permissoes import exigir_permissao


# Define a classe CrudController, responsável pelas operações básicas de cadastro.
# CRUD significa Create (criar), Read (consultar), Update (atualizar) e Delete (excluir).
class CrudController:

    # Define o método construtor, executado ao criar um objeto dessa classe.
    # arquivo indica o nome do arquivo JSON utilizado para armazenar os registros.
    # campos contém os campos que podem ser utilizados pelo módulo.
    # obrigatorios define quais campos precisam ser preenchidos; o parâmetro é opcional.
    def __init__(self, arquivo, campos, obrigatorios=None):

        # Armazena o nome do arquivo JSON que será utilizado pelo controlador.
        self.arquivo = arquivo

        # Armazena a lista de campos associados ao módulo.
        self.campos = campos

        # Armazena a lista de campos obrigatórios.
        # Se obrigatorios for None ou uma lista vazia, utiliza uma lista vazia.
        self.obrigatorios = obrigatorios or []

    # Define o método responsável por listar os registros cadastrados.
    def listar(self):

        exigir_permissao(self.arquivo, "listar")

        # Solicita à classe Persistencia todos os registros do arquivo configurado.
        # Retorna a lista de registros encontrada.
        return Persistencia.listar(self.arquivo)

    # Define o método responsável por salvar um registro novo ou atualizar um existente.
    # registro_id identifica o registro; se estiver vazio ou for falso, será criado um novo.
    # dados contém as informações que serão salvas.
    def salvar(self, registro_id, dados):

        acao = "editar" if registro_id else "criar"
        exigir_permissao(self.arquivo, acao)

        # As vendas devem sempre passar pelo controlador específico para baixar estoque.
        if self.arquivo == "vendas":
            from controllers.venda_controller import VendaController
            if registro_id:
                raise ValueError("Vendas já registradas não podem ser editadas diretamente. Exclua a venda para estornar o estoque e registre-a novamente.")
            return VendaController().registrar(dados)["id"]

        # Percorre todos os nomes de campos definidos como obrigatórios.
        for campo in self.obrigatorios:

            # Verifica se o campo atual foi preenchido.
            # dados.get(campo) obtém o valor correspondente ao nome do campo.
            # campo é enviado para a função para identificar o campo na mensagem de erro.
            campo_obrigatorio(dados.get(campo), campo)

        # Verifica se foi informado um ID para um registro existente.
        if registro_id:

            # Atualiza o registro correspondente no arquivo JSON.
            # Envia o nome do arquivo, o ID e os novos dados.
            Persistencia.atualizar(self.arquivo, registro_id, dados)

            # Retorna o ID convertido para número inteiro.
            return int(registro_id)

        # Se não houver ID, insere um novo registro no arquivo JSON.
        # A função inserir retorna o registro criado, incluindo seu ID.
        # ["id"] acessa o identificador do novo registro.
        return Persistencia.inserir(self.arquivo, dados)["id"]

    # Define o método responsável por excluir um registro pelo seu ID.
    def excluir(self, registro_id):

        exigir_permissao(self.arquivo, "excluir")

        if self.arquivo == "vendas":
            from controllers.venda_controller import VendaController
            return VendaController().excluir(registro_id)

        # Solicita à classe Persistencia que exclua o registro informado.
        # Retorna o resultado da operação, geralmente True se excluído ou False se não encontrado.
        return Persistencia.excluir(self.arquivo, registro_id)