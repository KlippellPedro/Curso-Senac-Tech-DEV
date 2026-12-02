import uuid
from config import FILE_PRODUTOS
from utils.persistencia import Persistencia
from models.produto import Produto

class ProdutoController:
    def __init__(self):
        self.produtos={}
        self._carregar_produtos()
    
    def _carregar_produtos(self):
        """Método privado que lê os registros dos produtos salvos no JSON e adiciona a memória volátil do sistema"""
        dados_json= Persistencia.carregar(FILE_PRODUTOS,[])
        for dados in dados_json:
            produto=Produto.from_dict(dados)
            self.produtos[produto.id_produto]= produto

    def _salvar_produtos(self):
        lista_produtos_dict=[prod.to_dict() for prod in self.produtos.values()]
        Persistencia.salvar(FILE_PRODUTOS, lista_produtos_dict)
    
    def obter_todos_produtos(self) -> list:
        """Retorna uma lista contenco todos os objetos de produtos ativos no catálogo, ordenados em ordem alfabética"""
        return sorted(self.produtos.values(), key=lambda prod: prod.nome)
    
    def obter_produtos_estoque_baixo(self, limite_alerta: int=5)->list:
        return [prod for prod in self.produtos.values() if prod.estoque <= limite_alerta]
    
    def cadastrar_produto(self, nome:str, preco_base:float, estoque_inicial:int, icone:str)-> tuple:
        """Cria e insere um novo sabor/produto no sistema caso ele possua dados válidos de cadastro"""
        if not nome.strip():
            return False, "O nome do produto não pode ficar em branco ou vazio."
        if preco_base<= 0:
            return False, "O preço do produto deve ser um valor maior que zero."
        if estoque_inicial<0:
            return False, "A quantidade em estoque inicial não pode ser menor que zero."
        id_novo= str(uuid.uuid4())
        novo_produto=Produto(id_novo,nome.strip(), preco_base,estoque_inicial, icone.strip())
        self.produtos[id_novo]= novo_produto
        self._salvar_produtos()
        return True, "Produtos adicionados com sucesso ao catalogo"
    
    def editar_produto(self,id_produto:str, nome:str, preco_base:float, icone:str)-> tuple:
        """Modifica as informações cadastrais de um produto existente atraves do seu identificador"""
        if id_produto not in self.produtos:
            return False, "Produto não localizado no sistema para realização de alteração"
        if not nome.strip() or preco_base <= 0:
            return False, "Dados invalidos. Verifique o nome do item e o valor."
        
        produto= self.produtos[id_produto]
        produto.nome=nome.strip()
        produto.preco_base=preco_base
        produto.icone=icone.strip()

        self._salvar_produtos()
        return True, "Informações do produto atualizadas com sucesso!"
    
    def alterar_quantidade_estoque(self, id_produto:str, quantidade_ajuste:int)->tuple:
        """Ajuste manualmente o inventario de um item no estoque somando ou subtraindo valores diretos"""
        if id_produto not in self.produtos:
            return False, "Produto não encontrado para execução do ajuste de estoque"
        
        produto=self.produtos[id_produto]
        if produto.atualizar_estoque(quantidade_ajuste):
            self._salvar_produtos()
            return True, "Quantidade em estoque alterada e registrada com sucesso."
        return False, f"Falha ao ajustar estoque. Quantidade deixaria o estoque negativo (Atual: {produto.estoque})."
    
    def excluir_produto(self, id_produto:str)-> tuple:
        """Remove um produto do catálogo do sistema atraves do seu identificador unico"""
        if id_produto in self.produtos:
            del self.produtos[id_produto]
            self._salvar_produtos()
            return True, "Produto removido ocm sucesso de todas sa listagens do catalogo"
        return False, "Impossivel excluir. Produto não foi identificado na base de dados"