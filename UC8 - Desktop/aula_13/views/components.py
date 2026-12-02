import customtkinter as ctk #  Importa o framework para construção de interfaces
from config import TEMA_CORES
class BotaoCustomizado(ctk.CTkButton):
    """Componente do botão padronizado com os cantos arredondados e cores"""
    def __init__(self,master,text:str,comando,cor_fundo:str=TEMA_CORES["primaria"], **kwargs):
        """Método construtor que customiza as propriedades do botão"""
        
        # Define a altura padrão somente se ela não foi informada
        kwargs.setdefault("height",40)
        # Define a largura padrão somente se ela não foi informada
        kwargs.setdefault("width",140)

        # Inicializa o botão personalizado
        super().__init__(master=master,text=text,command=comando,fg_color=cor_fundo,hover_color=TEMA_CORES["secundaria"],text_color="#FFFFFF",font=ctk.CTkFont(family="Arial",size=14,weight="bold"), corner_radius=10,**kwargs)
class CardProduto(ctk.CTkFrame):
    """Componente visual em formato de cartão para exibição dos produtos"""
    def __init__(self,master,produto,comando_adicionar,**kwargs):
        """Método construtor que renderiza as informações do produto"""

        # Inicializa o cartão do produto
        super().__init__(master=master,fg_color=TEMA_CORES["card_claro"], corner_radius=12, border_width=1,border_color="#E0E0E0",**kwargs)
        # Guarda a referência do produto associado ao cartão
        self.produto=produto

        # Camada 1 - Ícone/emoji do sabor
        # Cria um rótulo para exibir o emoji do sabor do sorvete
        self.lbl_icone=ctk.CTkLabel(self,text=produto.icone, font=ctk.CTkFont(size=40))
        # Posiciona o emoji dentro do cartão
        self.lbl_icone.pack(pady=(15,5))

        # Camada 2 - Nome e Sabor
        # Cria um rótulo para exibir o nome do sorvete
        self.lbl_nome=ctk.CTkLabel(self,text=produto.nome, font=ctk.CTkFont(family="Arial", size=16, weight="bold"), text_color=TEMA_CORES["texto_claro"])
        # Posiciona o nome abaixo do emoji
        self.lbl_nome.pack(pady=2)

        # Camada 3 - Preço para venda
        texto_preco=f"R$ {produto.preco_base:.2f}"
        # Cria um rótulo para exibir o preço
        self.lbl_preco=ctk.CTkLabel(self, text=texto_preco,font=ctk.CTkFont(family="Arial", size=14,weight="bold"), text_color=TEMA_CORES["primaria"])
        # Posiciona o preço abaixo do nome do sabor
        self.lbl_preco.pack(pady=2)

        # Camada 4: Indicadores do estoque disponivel
        # Define a cor do estoque: vermelha se estiver baixo, cinza se estiver normal
        cor_estoque=(TEMA_CORES["alerta"] if produto.estoque<=5 else "#666666")
        # Mostra o texto que informa a quantidade disponivel
        texto_estoque=f"Estoque: {produto.estoque}"

        # Cria um rotulo para exibir a quantidade em estoque
        self.lbl_estoque=ctk.CTkLabel(self,text=texto_estoque,font=ctk.CTkFont(family="Arial", size=12), text_color=cor_estoque)
        # Posiciona o estoque abaixo do preço
        self.lbl_estoque.pack(pady=(2,10))

        # Camada 5 - Botão adicionar ao carrinho
        # Cria o botão para adicionar o produto ao carrinho
        self.btn_add=BotaoCustomizado(self,text="[ Adicionar ]", comando=lambda: comando_adicionar(produto))
        # Posiciona o botão e expande sua largura dentro do cartão
        self.btn_add.pack(pady=(0,15), padx=15, fill="x")
    
    def atualizar_estoque(self,novo_estoque:int):
        """Atualiza a quantidade e a cor do indicador do estoque"""
        self.produto.estoque=novo_estoque
        # Atualiza o texto exibido no catão
        self.lbl_estoque.configure(text=f"Estoque: {novo_estoque}")
        # Atualiza a cor conforme a quantidade disponivel
        cor_estoque=(TEMA_CORES["alerta"] if novo_estoque<=5 else "#666666")
        # Aplica a nova cor ao texto do estoque
        self.lbl_estoque.configure(text_color=cor_estoque)

class CardKPI(ctk.CTkFrame):
    """Painel retangular utilizado para exibir indicadores gerenciais"""
    def __init__(self,master,titulo:str,valor:str,cor_destaque:str=TEMA_CORES["texto_claro"], **kwargs):
        """Método construtor que organiza o título e o valor do indicador"""
        # Inicializa o cartão do indicador
        super().__init__(master=master,fg_color=TEMA_CORES["card_claro"], corner_radius=10, border_width=1,border_color="#E0E0E0", **kwargs)
        # Sub elemento 1 - Título do indicador
        # Cria um rotulo com o titulo em letras maiusculas
        self.lbl_titulo=ctk.CTkLabel(self,text=titulo.upper(),font=ctk.CTkFont(family="Arial", size=11, weight="bold"), text_color="#888888")
        # Posiciona o titulo à esquerda, com espaçamento interno
        self.lbl_titulo.pack(pady=(12,2), padx=15, anchor="w")

        # Sub elemento 2 - valor numérico em destaque
        # Cria um rótulo para exibir o valor do indicador
        self.lbl_valor=ctk.CTkLabel(self,text=valor,font=ctk.CTkFont(family="Arial", size=22, weight="bold"), text_color=cor_destaque)
        # Posiciona o valor abaixo do titulo
        self.lbl_valor.pack(pady=(0,12), padx=15,anchor="w")

    def atualizar_valor(self,novo_valor:str):
        """Atualiza o valor exibido sem recriar o componente"""
        self.lbl_valor.configure(text=novo_valor)