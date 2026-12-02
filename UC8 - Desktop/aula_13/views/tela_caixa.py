import customtkinter as ctk
from tkinter import messagebox, ttk
from config import TEMA_CORES, REGRAS_PAGAMENTO
from views.components import CardProduto, BotaoCustomizado
from models.carrinho import Carrinho

class TelaCaixa(ctk.CTkFrame):
    def __init__(self, master, login_controller, produto_controller, venda_controller, callback_menu=None):
        super().__init__(master=master, fg_color=TEMA_CORES["fundo_claro"])
        self.login_controller = login_controller
        self.produto_controller = produto_controller
        self.venda_controller = venda_controller
        self.callback_menu = callback_menu

        self.carrinho_atual = Carrinho()
        self.pack(fill="both", expand=True)
        self._construir_layout_base()

    def _construir_layout_base(self):
        ''' Método que cria as divisões da tela (topo, menu lateral, catálogo e painel do carrinho)'''
        # 1 - Barra superior (header)
        self.pnl_topo = ctk.CTkFrame(self, height=60, fg_color=TEMA_CORES["secundaria"], corner_radius=0)
        self.pnl_topo.pack(side="top", fill="x") 
        self.pnl_topo.pack_propagate(False)

        # Nome do sistema alinhado à esquerda na barra superior
        self.lbl_titulo_app = ctk.CTkLabel(self.pnl_topo, text="🍨 Sorveteria TabajaraCorp", 
                                           font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
                                           text_color="#FFFFFF")
        self.lbl_titulo_app.pack(side="left", padx=20, pady=15)

        # Nome do funcionário ativo coletado dinamicamente da sessão do controlador do login
        nome_operador = self.login_controller.usuario_atual.nome if self.login_controller.usuario_atual else "Operador"   
        self.lbl_operador = ctk.CTkLabel(self.pnl_topo, text=f"Operador: {nome_operador}", 
                                           font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                                           text_color="#FFFFFF")
        self.lbl_operador.pack(side="right", padx=20, pady=18)

        ''' Container principal do conteúdo (abaixo do topo)'''
        self.container_corpo = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.container_corpo.pack(side="top", fill="both", expand=True)

        ''' 2 - Barra de navegação lateral'''
        self.pnl_sidebar = ctk.CTkFrame(self.container_corpo, width=180, fg_color=TEMA_CORES["card_escuro"],
                                        corner_radius=0)
        self.pnl_sidebar.pack(side="left", fill="y")
        self.pnl_sidebar.pack_propagate(False)

        ''' Botões de navegação interna da sidebar utilizando nosso componente do BotaoCustomizado'''
        self.btn_nav_caixa = BotaoCustomizado(self.pnl_sidebar, text="Caixa", comando=None, 
                                              cor_fundo=TEMA_CORES["primaria"])
        self.btn_nav_caixa.pack(fill="x", padx=10, pady=(20, 5))

        ''' Botão para fechar a sessão atual e retornar o sistema de volta a tela de autenticação'''
        self.btn_nav_logout = BotaoCustomizado(self.pnl_sidebar, text="Sair do sistema", 
                                               comando=self._executar_logout, 
                                              cor_fundo="#A04040")
        self.btn_nav_logout.pack(side="bottom", fill="x", padx=10, pady=20)

        ''' Se o usuário logado for um adm, renderiza o botão extra de retorno ao menu admin na sidebar'''
        if self.login_controller.usuario_atual and self.login_controller.usuario_atual.e_admin():
            self.btn_nav_admin = BotaoCustomizado(self.pnl_sidebar, text="⚙️ Painel Admin", 
                                                  comando=lambda: self.callback_menu("admin") 
                                                  if self.callback_menu else None, 
                                                  cor_fundo=TEMA_CORES["secundaria"])
            self.btn_nav_admin.pack(fill="x", padx=10, pady=5)

        ''' 3 - Área central - catálogo de produtos'''
        # Frame centralizado que contará a grade com os sorvetes cadastrados no sistema
        self.pnl_catalogo = ctk.CTkFrame(self.container_corpo, fg_color="transparent")
        self.pnl_catalogo.pack(side="left", fill="both", expand=True, padx=15, pady=15)

        # Título da listagem do catálogo empresso em cima da grade de sorvetes
        self.lbl_tit_catalogo = ctk.CTkLabel(self.pnl_catalogo, text="Escolha os sabores de sorvete:", 
                                             font=ctk.CTkFont(family="Arial", size=16, weight="bold"), 
                                             text_color=TEMA_CORES["texto_claro"])
        self.lbl_tit_catalogo.pack(anchor="w", pady=(0, 10))

        ''' Cria uma sub-area rolável para permitir navegar pelos produtos mesmo se houver muitos cadastros'''
        self.scroll_grid = ctk.CTkScrollableFrame(self.pnl_catalogo, fg_color="transparent")
        self.scroll_grid.pack(fill="both", expand=True)

        # 4 - Coluna lateral direita - carrinho e resumo financeiro 
        self.pnl_direito = ctk.CTkFrame(self.container_corpo, width=380, fg_color=TEMA_CORES["card_claro"],
                                        corner_radius=10, border_width=1, border_color="#E0E0E0")
        self.pnl_direito.pack(side="right", fill="y", padx=15, pady=15)
        self.pnl_direito.pack_propagate(False)

        # Título identificador do carrinho de compras posicionado no topo da coluna direita
        self.lbl_tit_carrinho = ctk.CTkLabel(self.pnl_direito, text="Itens adicionados", 
                                             font=ctk.CTkFont(family="Arial", size=15, weight="bold"), 
                                             text_color=TEMA_CORES["texto_claro"])
        self.lbl_tit_carrinho.pack(anchor="w", padx=15, pady=(15, 5))

        # Tabela de itens (Treview nativo do tkinter para listagem)
        estilo_tabela = ttk.Style()
        estilo_tabela.theme_use("clam")
        estilo_tabela.configure("Treeview", rowheight=30, font=("Arial", 11))

        # Cria a tabela definindo as três colunas estruturais básicas exigidas pelo carrinho
        self.tabela_carrinho = ttk.Treeview(self.pnl_direito, columns=("sabor", "qtd", "subtotal"), 
                                            show="headings", height=10)
        self.tabela_carrinho.heading("sabor", text="Sabor/produto", anchor="w")   
        self.tabela_carrinho.heading("qtd", text="Qtd", anchor="center")   
        self.tabela_carrinho.heading("subtotal", text="Subtotal", anchor="e")

        # Define a largura física e o alinhamento de texto interno para cada uma das colunas da tabela   
        self.tabela_carrinho.column("sabor", width=180, anchor="w")   
        self.tabela_carrinho.column("qtd", width=60, anchor="center")   
        self.tabela_carrinho.column("subtotal", width=90, anchor="e")   
        self.tabela_carrinho.pack(fill="x", padx=15, pady=5)

        # Seção de interação do carrinho (botões mais, menos e excluir)
        self.pnl_botoes_item = ctk.CTkFrame(self.pnl_direito, fg_color="transparent")
        self.pnl_botoes_item.pack(fill="x", padx=15, pady=5)

        # Botão para incrementar a quantidade do item selecionado na tabela do carrinho
        self.btn_inc = BotaoCustomizado(self.pnl_botoes_item, text=" + ", comando=self._incrementar_item, 
                                        width=45, height=30)
        self.btn_inc.pack(side="left", padx=2)

        # Botão para decrementar a quantidade do item selecionado na tabela do carinho
        self.btn_dec = BotaoCustomizado(self.pnl_botoes_item, text=" - ", comando=self._decrementar_item, 
                                        width=45, height=30, cor_fundo="#D08030")
        self.btn_dec.pack(side="left", padx=2)  

        # Botão para limpar e remover completamente a linha selecionada de texto do carrinho
        self.btn_remover_item = BotaoCustomizado(self.pnl_botoes_item, text="Remover", 
                                                 comando=self._remover_item_completo, 
                                        width=80, height=30, cor_fundo=TEMA_CORES["alerta"])
        self.btn_remover_item.pack(side="right", padx=2) 

        # Seção de fechamento financeiro e pagamento
        self.lbl_total_bruto = ctk.CTkLabel(self.pnl_direito, text="Total bruto R$ 0,00", 
                                            font=ctk.CTkFont(family="Arial", size=16, weight="bold"), 
                                            text_color=TEMA_CORES["texto_claro"])
        self.lbl_total_bruto.pack(anchor="w", padx=15, pady=(15, 5))

        ''' Menu suspenso contendo as 6 opções de forma de pagamento válidas no negócio'''
        self.lbl_txt_pag = ctk.CTkLabel(self.pnl_direito, text="Forma de pagamento:", 
                                        font=ctk.CTkFont(family="Arial", size=11, weight="bold"), 
                                        text_color="#666666")
        self.lbl_txt_pag.pack(anchor="w", padx=15, pady=(5, 0))

        formas_pagamento_lista = list(REGRAS_PAGAMENTO.keys())
        self.cb_pagamento = ctk.CTkComboBox(self.pnl_direito, values=formas_pagamento_lista, 
                                            state="readonly", width=350, height=35, corner_radius=8)
        self.cb_pagamento.set("Dinheiro")
        self.cb_pagamento.pack(padx=15, pady=5)

        # Botão mestre de fechamento de caixa encarregado de rodar os processadores de transação da venda
        self.btn_finalizar_venda = BotaoCustomizado(self.pnl_direito, text="Finalizar venda", 
                                                    comando=self._finalizar_venda, 
                                                    cor_fundo=TEMA_CORES["sucesso"])
        self.btn_finalizar_venda.pack(fill="x", padx=15, pady=(20, 10))

        # Renderiza a grade inicial carregando os cards de sorvetes na tela
        self.atualizar_grid_produtos()

    def atualizar_grid_produtos(self):
        ''' Limpa a grade de exibição e renderiza os cards de produtos atualizados do catálogo'''
        for componente in self.scroll_grid.winfo_children():
            componente.destroy()

        lista_produtos = self.produto_controller.obter_todos_produtos()

        colunas_maximas = 3
        linha_atual = 0
        coluna_atual = 0

        for produto in lista_produtos:
            card = CardProduto(self.scroll_grid, produto, comando_adicionar=self._adicionar_ao_carrinho)
            card.grid(row=linha_atual, column=coluna_atual, padx=10, pady=10, sticky="nsew")

            coluna_atual += 1
            if coluna_atual >= colunas_maximas:
                coluna_atual = 0
                linha_atual += 1

    def _adicionar_ao_carrinho(self, produto):
        ''' Captura o clique do card do produto e tenta inserir no modelo do carrinho'''
        if self.carrinho_atual.adicionar_produto(produto, 1):
            self._atualizar_visual_carrinho()
        else:
            messagebox.showwarning("Estoque esgotado", 
                                   f"Não há estoque suficiente para o sabor: {produto.nome}")
            
    def _atualizar_visual_carrinho(self):
        ''' Sincroniza os dados do modelo do carrinho com a listagem gráfica da tabela Treeview'''
        for linha in self.tabela_carrinho.get_children():
            self.tabela_carrinho.delete(linha)

        for item in self.carrinho_atual.itens.values():
            self.tabela_carrinho.insert(
                "", "end", iid=item.produto.id_produto,
                values=(item.produto.nome, item.quantidade, f"R$ {item.subtotal:.2f}")
            )            
        ''' Atualiza o texto do rótulo do total bruto com o somatório atual do carrinho formatado'''
        self.lbl_total_bruto.configure(text=f"Total bruto R$ {self.carrinho_atual.total_base:.2f}")

    def _obter_id_selecionado(self) -> str:
        # continuamos na segunda....
        ''' Método que indentifica e retorna o ID do produto selecionado na tabela pelo operador'''
        selecao = self.tabela_carrinho.selection()
        if not selecao: # Verifica se o operador clicou nos botões de controle sem selecionar nenhuma linha
            messagebox.showinfo("Aviso", "Por favor, selecione um item na lista do carrinho primeiro")
            return "" # Retorna uma string vazia indicando falha na seleção
        return selecao[0] # Retorna o identificador único iid que corresponde ao id_produto

    def _incrementar_item(self):
        ''' Aumenta em 1 unidade o item selecionado na tabela do carrinho'''
        id_prod = self._obter_id_selecionado()
        if id_prod: # Se houver um item válido selecionado pelo operador
            produto = self.produto_controller.produtos[id_prod]
            self._adicionar_ao_carrinho(produto)

    def _decrementar_item(self):
        ''' Reduz em 1 unidade a quantidade do item selecionado no carrinho'''
        id_prod = self._obter_id_selecionado()
        if id_prod:
            self.carrinho_atual.remover_ou_decrementar_produto(id_prod, 1)
            self._atualizar_visual_carrinho()

    def _remover_item_completo(self):
        ''' Remove por completo todas as unidades do item selecionado de dentro do carrinho'''
        id_prod = self._obter_id_selecionado()
        if id_prod:
            quantidade_total = self.carrinho_atual.itens[id_prod].quantidade
            self.carrinho_atual.remover_ou_decrementar_produto(id_prod, quantidade_total)
            self._atualizar_visual_carrinho()

    def _finalizar_venda(self):
        ''' Valida os parâmetros, fecha a venda no controlador e gera a nota fiscal na tela'''
        if not self.carrinho_atual.itens: # Verifica se o operador tentou finalizar a venda sem produtos add
            messagebox.showwarning("Carrinho vazio", "Adicione pelo menos um produto ao carrinho antes de finalizar ")
            return

        forma_pagto = self.cb_pagamento.get()# Coleta a string da forma de pagamento selecinada no combobox
        ''' Captura as informações do oprrador logado no sistema para fins de auditoria na nota'''
        id_caixa = self.login_controller.usuario_atual.id_usuario if self.login_controller.usuario_atual else "000"
        nome_caixa = self.login_controller.usuario_atual.nome if self.login_controller.usuario_atual else "Balcão"

        ''' Dispara o processamento definitivo da venda no controlador de vendas do sistema'''
        sucesso, resultado = self.venda_controller.processar_fechamento_venda(
            self.carrinho_atual, forma_pagto, id_caixa, nome_caixa
        )                                            

        if sucesso: # Se a venda passou em todas as regras de negócio, baixou o estoque e foi salvo com sucesso
            ''' Cria uma janela pop-up customizado simulando a saída da bobina de impressão do cupom fiscal'''
            janela_cupom = ctk.CTkToplevel(self)# Instancia uma nova janela flutuante sobreposta à tela atual
            janela_cupom.title("Impressão de comprovante - Sorveteria TabajaraCorp")
            janela_cupom.geometry("450x550")
            janela_cupom.resizable(False, False)# Trava o redimencionamento
            janela_cupom.grab_set()# Foca a atenção nesta janela impedindo cliques na tela de trás

            ''' Caixa de texto rolável para exibir o cupom formatado'''
            txt_comprovante = ctk.CTkTextbox(janela_cupom, font=("Courier New", 12), fg_color="#FFFFE0", 
            text_color="#000000")
            txt_comprovante.pack(fill="both", expand=True, padx=15, pady=15)
            txt_comprovante.insert("0.0", resultado)
            txt_comprovante.configure(state="disabled")

            self._atualizar_visual_carrinho()
            self.atualizar_grid_produtos()
        else:
            messagebox.showerror("Erro na venda", f"Não foi possível processar a transação:\n{resultado}")

    def _executar_logout(self):
        ''' Encerra a sessão operacional atual no caixa e comanda o retorno seguro do sistema para 
        tela de login'''
        if self.carrinho_atual.itens:
            confirmar = messagebox.askyesno("Confirmar saída", 
            "Existem itens no carrinho. Deseja cancelar a venda atual e sair?")
            if not confirmar: # Se o operador clicar em não
                return # Aborta o logout e mantém a tela do caixa intacta e ativa

        self.carrinho_atual.limpar_carrinho()
        self.login_controller.deslogar()
        if self.callback_menu:
            self.callback_menu("login")