import customtkinter as ctk
from tkinter import messagebox,ttk
from config import TEMA_CORES
from views.components import CardKPI,BotaoCustomizado

"""Importação do MATPLOTLIB para integração nativa de gráficos no tkinter"""
import matplotlib # importa a biblioteca de plotagem matemática e visualização de dados
matplotlib.use("TkAgg") # define o backend estável do Matplotlib para renderização dentro da janela
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
"""Importa o container para injetar gráficos como widgets"""
from matplotlib.figure import Figure # classe Figure para construir a estrutura matemática do gráfico

class TelaAdmin(ctk.CTkFrame):
    def __init__(self,master,login_controller,produto_controller,venda_controller,relatorio_controller,callback_menu=None):
        super().__init__(master=master,fg_color=TEMA_CORES["fundo_claro"])
        self.login_controller=login_controller
        self.produto_controller=produto_controller
        self.venda_controller=venda_controller
        self.relatorio_controller=relatorio_controller
        self.callback_menu=callback_menu

        self.canvas_grafico=None
        self.pack(fill="both", expand=True)
        self._contruir_layout_base()
    
    def _contruir_layout_base(self):
        """Método privado que desenha o cabeçalho gerencial e a estrutura modular de abas organizadas"""
        # Cabeçalho Administrativo - header
        self.pnl_topo=ctk.CTkFrame(self, height=60,fg_color=TEMA_CORES["secundaria"], corner_radius=0)
        self.pnl_topo.pack(side="top", fill="x")
        self.pnl_topo.pack_propagate(False) # Impede a carra de se auto-redimencionar

        # Título em destaque indicando a área de gerência central
        self.lbl_tit_admin=ctk.CTkLabel(self.pnl_topo, text="⚙️ Painel de controle administrativo", font=ctk.CTkFont(family="Arial", size=18, weight="bold"), text_color="#FFFFFF")
        self.lbl_tit_admin.pack(side="left",padx=20,pady=15)
        """Botão de retorno rápido para o ponto de venda do caixa"""
        self.btn_voltar_caixa=BotaoCustomizado(self.pnl_topo,text="🏪 Ir para o caixa", comando=lambda:self.callback_menu("caixa") if self.callback_menu else None, cor_fundo=TEMA_CORES["primaria"], width=140,height=35)
        self.btn_voltar_caixa.pack(side="right", padx=20,pady=12)

        """Sistema de abas gerenciais. Componenete que cria abas superiores clicáveis separando o sistema por contextos de gestão"""
        self.abas=ctk.CTkTabview(self, segmented_button_selected_color=TEMA_CORES["secundaria"], segmented_button_unselected_color=TEMA_CORES["primaria"])
        self.abas.pack(fill="both", expand=True, padx=15,pady=10)

        """Cria fisicamente as 5 abas administrativas"""
        self.aba_dash=self.abas.add("Dashboard")
        self.aba_prod=self.abas.add("Catálogo Produto")
        self.aba_estoque=self.abas.add("Estoque")
        self.aba_user=self.abas.add("Usuário")
        self.aba_relatorio=self.abas.add("Relatório")

        self._construir_aba_dashboard()
        """Vincula um evento para atualizar os dados automaticamente toda vez que o admin clicar entre as abas"""
        self.abas.configure(command=self._ao_alternar_aba)
    
    # Detalhamento da aba 1: Dashboard gerencial
    def _construir_aba_dashboard(self):
        """Container de cards dos indicadores. Cria uma linha horizontal no topo da aba do dashboard para enfileirar as métricas"""
        self.pnl_kpis=ctk.CTkFrame(self.aba_dash,fg_color="transparent")
        self.pnl_kpis.pack(side="top", fill="x", pady=10)
        """Instancia e posiciona os 4 cartões KPI utilizando nosso componente de modularizado CardKPI"""
        self.kpi_faturamento_dia=CardKPI(self.pnl_kpis, titulo="Faturamento Hoje", valor="R$ 0,00", cor_destaque=TEMA_CORES["sucesso"])
        self.kpi_faturamento_dia.pack(side="left", fill="x", expand=True, pady=5)
        
        self.kpi_faturamento_mes=CardKPI(self.pnl_kpis, titulo="Faturamento Mês", valor="R$ 0,00", cor_destaque=TEMA_CORES["secundaria"])
        self.kpi_faturamento_mes.pack(side="left", fill="x", expand=True, pady=5)
        
        self.kpi_sabor_campeao=CardKPI(self.pnl_kpis,titulo="Sabor mais vendido", valor="-",cor_destaque=TEMA_CORES["primaria"])
        self.kpi_sabor_campeao.pack(side="left", fill="x", expand=True,padx=5)

        self.kpi_estoque_baixo=CardKPI(self.pnl_kpis,titulo="Itens com estoque baixo", valor="0", cor_destaque=TEMA_CORES["alerta"])
        self.kpi_estoque_baixo.pack(side="left", fill="x",expand=True,padx=5)

        """Container do gráfico. Painel central inferior reservado exclusivamente para renderizar o gráfico de pizza do ranking de vendas"""
        self.pnl_grafico_container=ctk.CTkFrame(self.aba_dash,fg_color=TEMA_CORES["card_claro"], corner_radius=10,border_width=1,border_color="#E0E0E0")
        self.pnl_grafico_container.pack(side="top", fill="both", expand=True, pady=10)

        """Inicializa os dados gerenciais nos cartões e o gráfico na abertura da tela"""
        self.atualizar_dados_dashboard()
    
    def atualizar_dados_dashboard(self):
        """Coleta as estatisticas reais processadas pelo controlador de relatórios e desenha os gráficos na view"""
        dados=self.relatorio_controller.obter_dados_dashboard()
        """Sincroniza e substitui os textos brutos dos labels internos de cada CardKPI com os valores reais atualizados"""
        self.kpi_faturamento_dia.lbl_valor.configure(text=f"R$ {dados['faturamento_dia']:.2f}")
        self.kpi_faturamento_mes.lbl_valor.configure(text=f"R$ {dados['faturamento_mes']:.2f}")
        self.kpi_sabor_campeao.lbl_valor.configure(text=str(dados['sabor_mais_vendido']))
        self.kpi_estoque_baixo.lbl_valor.configure(text=str(dados['total_baixo_estoque']))

        """Renderização matemática do gráfico com Matplotlib. Destrói o canva do gráfico anterior se ele existir para liberar memória e evitar renderização duplicada"""
        if self.canvas_grafico:
            self.canvas_grafico.get_tk_widget().destroy()

        """Cria a instância de Figure"""
        figura=Figure(figsize=(5, 3.5), dpi=100, facecolor="#FFFFFF")
        eixo_grafico=figura.add_subplot(111)
        """Adiciona um sub-gráfico padrão único (matrix 1x1, índice 1)"""

        ranking_sabores=dados["ranking_sabores"]

        if ranking_sabores:
            fatias_valores=list(ranking_sabores.values())
            legendas_nomes=list(ranking_sabores.keys())

            cores_paleta=["#4CC9F0", "#7209B7","#FFB703", "#2ECC71", "#E74C3C", "#A8DADC"]

            eixo_grafico.pie(fatias_valores,labels=legendas_nomes, autopct="%1.1f%%", startangle=90, colors=cores_paleta[:len(legendas_nomes)], textprops={'fontsize':10, 'fontname': 'Arial'})
            eixo_grafico.set_title("Ranking de sabores mais vendidos (saidas %)", fontsize=12,fontweight="bold",fontname="Arial", pad=15)
        else:
            """Caso a sorveteria não tenha computado nenhuma venda no historico ainda"""
            eixo_grafico.text(0.5,0.5, "Nenhuma venda computada no perodo\n para renderização de gráficos estáticos.", ha="center",va="center",fontsize=12,color="#888888")
            eixo_grafico.axis("off")
        
        self.canvas_grafico=FigureCanvasTkAgg(figura,master=self.pnl_grafico_container)
        self.canvas_grafico.draw()
        self.canvas_grafico.get_tk_widget().pack(fill="both", expand=True,padx=20,pady=15)

    ''' Dashboard da aba 2: catálogo de produtos '''
    def _construir_aba_catalogo(self):
        ''' Método que desenha a tabela de listagem de sorvetes e o formulário de cadastro/edição.
        Divide a aba em dois paineis: esquerdo (tabela de itens) e direito (formulário) '''
        self.pnl_corpo_prod = ctk.CTkFrame(self.aba_prod, fg_color="transparent")
        self.pnl_corpo_prod.pack(fill="both", expand=True, padx=5, pady=5)

        # Painel esquerdo - listagem
        self.pnl_lista_prod = ctk.CTkFrame(self.pnl_corpo_prod,fg_color="transparent")
        self.pnl_lista_prod.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Tabela estruturada para listar os produtos do catálogo
        self.tabela_produtos = ttk.Treeview(self.pnl_lista_prod, columns=("id", "icone", "nome", "preco"), show="headings")
        self.tabela_produtos.heading("id", text="ID Produto")
        self.tabela_produtos.heading("icone", text="Ícone")
        self.tabela_produtos.heading("nome", text="Sabor / Nome")
        self.tabela_produtos.heading("preco", text="Preço base")

        # Define as larguras e alinhamentos das colunas
        self.tabela_produtos.column("id", width=100, anchor="center")
        self.tabela_produtos.column("icone", width=60, anchor="center")
        self.tabela_produtos.column("nome", width=200, anchor="center")
        self.tabela_produtos.pack(fill="both", expand=True)

        ''' Vincula o clique na linha para carregar os dados automaticamente nos campos do formulário '''
        self.tabela_produtos.bind("<<TreeviewSelect>>", self._ao_selecionar_produto_tabela)

        # Painel direito: formulário de cadastro / edição
        self.pnl_form_prod = ctk.CTkFrame(self.pnl_corpo_prod, width=300, fg_color=TEMA_CORES["card_claro"], corner_radius=10, border_width=1, border_color="#E0E0E0")
        self.pnl_form_prod.pack(side="right", fill="y")
        self.pnl_form_prod.pack_propagate(False)

        self.lbl_tit_form = ctk.CTkLabel(self.pnl_form_prod, text="📝 Formulário de produto", font=ctk.CTkFont(family="Arial", size=14, weight="bold"), text_color=TEMA_CORES["texto_claro"])
        self.lbl_tit_form.pack(pady=15)

        # Campo oculto na memória para guardar o ID do produto em caso de edição
        self.id_produto_selecionado = ""

        # Campo de entrada: Nome/sabor
        ctk.CTkLabel(self.pnl_form_prod, text="Nome do sabor:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20)
        self.txt_prod_nome = ctk.CTkEntry(self.pnl_form_prod, width=260, corner_radius=6)
        self.txt_prod_nome.pack(padx=20, pady=(2, 10))

        # Campo de entrada: Preço base
        ctk.CTkLabel(self.pnl_form_prod, text="Preço de venda R$:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20)
        self.txt_prod_preco = ctk.CTkEntry(self.pnl_form_prod, placeholder_text="0.00", width=260, corner_radius=6)
        self.txt_prod_preco.pack(padx=20, pady=(2, 10))

        # Campo de entrada: Ícone / Emoji
        ctk.CTkLabel(self.pnl_form_prod, text="Emoji / Ícone representativo:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20)
        self.txt_prod_icone = ctk.CTkEntry(self.pnl_form_prod, placeholder_text="ex: 🍨, 🍫, 🍓", width=260, corner_radius=6)
        self.txt_prod_icone.pack(padx=20, pady=(2, 10))

        # Botões de ação do formulário
        self.btn_salvar_prod = BotaoCustomizado(self.pnl_form_prod, text="Gravar / Salvar", comando=self._salvar_produto_formulario, cor_fundo=TEMA_CORES["sucesso"])
        self.btn_salvar_prod.pack(fill="x", padx=20, pady=5)

        self.btn_salvar_prod = BotaoCustomizado(self.pnl_form_prod, text="Limpar campos", comando=self._limpar_formulario_produto, cor_fundo="#888888")
        self.btn_salvar_prod.pack(fill="x", padx=20, pady=5)

        self.btn_salvar_prod = BotaoCustomizado(self.pnl_form_prod, text="Excluir produto", comando=self._excluir_produto_catalogo, cor_fundo=TEMA_CORES["alerta"])
        self.btn_salvar_prod.pack(fill="x", padx=20, pady=5)
        
        # Inicializa a listagem carregando os dados na tabela
        self.recarregar_tabela_produtos()
    
    def recarregar_tabela_produtos(self):
        ''' Limpa a tabela e insere todos os produtos atualizados vindos do controlador '''
        for linha in self.tabela_produtos.get_children():
            self.tabela_produtos.delete(linha)
        
        for prod in self.produto_controller.obter_todos_produtos():
            self.tabela_produtos.insert("", "end", iid=prod.id_produto, values=(prod.id_produto[:8], prod.icone, prod.nome, f"R${prod.preco_base:.2f}"))
    
    def _ao_selecionar_produto_tabela(self, event):
        ''' Gatilho acionado ao clicar em uma linha da tabela, preenchendo o formulário para edição '''
        selecao = self.tabela_produtos.selection()
        if not selecao:
            return
        
        # Armazena o ID real completo do produto selecionado
        self.id_produto_selecionado = selecao[0]
        prod = self.produto_controller.produtos[self.id_produto_selecionado]

        # Insere os dados do objeto nos inputs do texto
        self.txt_prod_nome.delete(0, "end")
        self.txt_prod_nome.insert(0, prod.nome)
        self.txt_prod_preco.delete(0, "end")
        self.txt_prod_preco.insert(0, f"{prod.preco_base:.2f}")
        self.txt_prod_icone.delete(0, "end")
        self.txt_prod_icone.insert(0, prod.icone)
    
    def _limpar_formulario_produto(self):
        ''' Reseta as variáveis e limpa todas as caixas de texto do formulário '''
        self.id_produto_selecionado = ""
        self.txt_prod_nome.delete(0, "end")
        self.txt_prod_preco.delete(0, "end")
        self.txt_prod_icone.delete(0, "end")
        self.tabela_produtos.selection_remove(self.tabela_produtos.selection())
    
    def _salvar_produto_formulario(self):
        ''' Processa a operação de gravação, indentificando se é um novo cadastro ou edição de item existente '''
        nome = self.txt_prod_nome.get()
        icone = self.txt_prod_icone.get() if self.txt_prod_icone.get() else "🍨"

        try:
            preco = float(self.txt_prod_preco.get().replace(",","."))
        except ValueError:
            messagebox.showerror("Error de formato", "O preço digitado deve ser um número decimal válido")
            return
        
        if self.id_produto_selecionado:
            sucesso, msg = self.produto_controller.editar_produto(self.id_produto_selecionado, nome, preco, icone)
        
        else:
            sucesso, msg = self.produto_controller.cadastrar_produto(nome, preco, 0, icone)

        if sucesso:
            messagebox.showinfo("Sucesso", msg)
            self._limpar_formulario_produto()
            self.recarregar_tabela_produtos()
        else:
            messagebox.showerror("Erro na operação", msg)
    
    def _excluir_produto_catalogo(self):
        ''' Dispara a remoção permanente do item selecionado após a confirmação de segurança '''
        if not self.id_produto_selecionado:
            messagebox.showinfo("Aviso", "Selecione primeiro na tabela o produto que deseja remover.")
            return
        
        confirmar = messagebox.askyesno("Confirmar exclusão", "Tem certeza que deseja excluir este sabor?")
        if confirmar:
            sucesso, msg = self.produto_controller.excluir_produto(self.id_produto_selecionado)
            if sucesso:
                messagebox.showinfo("Sucesso", msg)
                self._limpar_formulario_produto()
                self.recarregar_tabela_produtos()
            else:
                messagebox.showerror("Erro", msg)
    
    # Detalhamento da aba 3: controle de estoque (inventário)
    def _construir_aba_estoque(self):
        ''' Método que monta a interface focada na entrada e ajuste rápido do saldo das mercadorias. '''
        self.pnl_corpo_est = ctk.CTkFrame(self.aba_estoque, fg_color="transparent")
        self.pnl_corpo_est.pack(fill="both", expand=True, padx=5, pady=5)

        # Tabela simplificada para visualização do estoque e alertas
        self.tabela_estoque = ttk.Treeview(self.pnl_corpo_est, columns=("nome", "estoque", "status"), show="headings")
        self.tabela_estoque.heading("nome", text="Sabor / produto")
        self.tabela_estoque.heading("estoque", text="Qtd estoque físico")
        self.tabela_estoque.heading("status", text="Condição / alerta")

        self.tabela_estoque.column("nome", width=250, anchor="w")
        self.tabela_estoque.column("estoque", width=120, anchor="center")
        self.tabela_estoque.column("status", width=150, anchor="center")
        self.tabela_estoque.pack(side="left", fill="both", expand=True, padx=(0, 15))

        # Painel lateral direito com inputs para lançamentos manuais de carga de reposição
        self.pnl_ajuste_est = ctk.CTkFrame(self.pnl_corpo_est, width=280, fg_color=TEMA_CORES["card_claro"], corner_radius=10, border_width=1, border_color="#E0E0E0")
        self.pnl_ajuste_est.pack(side="right", fill="y")
        self.pnl_ajuste_est.pack_propagate(False)

        ctk.CTkLabel(self.pnl_ajuste_est, text="🎁 Entrada de mercadoria", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=15)

        ctk.CTkLabel(self.pnl_ajuste_est, text="Quantidade a adicionar", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=20)
        self.txt_est_qtd = ctk.CTkEntry(self.pnl_ajuste_est, placeholder_text="Ex: 10, 20, 50", width=240, corner_radius=6)
        self.txt_est_qtd.pack(padx=20, pady=(2, 20))

        self.btn_lancar_est = BotaoCustomizado(self.pnl_ajuste_est, text="Lançar reposição", comando=self._executar_ajuste_estoque, cor_fundo=TEMA_CORES["primaria"])
        self.btn_lancar_est.pack(fill="x", padx=20, pady=10)

        self.recarregar_tabela_estoque()
    
    def recarregar_tabela_estoque(self):
        """ Atualiza os dados da tabela de estoque e aplicando as flags visuais de alerta"""
        for linha in self.tabela_estoque.get_children():
            self.tabela_estoque.delete(linha)

        for prod in self.produto_controller.obter_todos_produtos():
            # Define um tag de texto baseado no volume fisisco disponivel
            condicao="✅ Normal" if prod.estoque>5 else "⚠️ Critico (estoque baixo)"
            self.tabela_estoque.insert("", "end", iid=prod.id_produto, values=(f"{prod.icone} {prod.nome}", prod.estoque, condicao))
    
    def _executar_ajuste_estoque(self):
        """Coleta a linha marcada na tabela e injeta a quantidade informada direto no controlador"""
        selecao=self.tabela_estoque.selection()
        if not selecao:
            messagebox.showinfo("Aviso", "Selecione o produto que deseja reabastecer diretamente na tabela ao lado")
            return
        id_prod=selecao[0]
        try:
            qtd_aljuste=int(self.txt_est_qtd.get())
            if qtd_aljuste<=0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Valor inválido", "Digite um número inteiro maior que zero")
            return
        
        # Execute o incremento chamado o controlador mestre
        sucesso, msg=self.produto_controller.alterar_quantidade_estoque(id_prod,qtd_aljuste)
        if sucesso:
            messagebox.showinfo("Sucesso", "Inventário atualizado com êxito!")
            self.txt_est_qtd.delete(0,"end")
            self.recarregar_tabela_estoque()
        else:
            messagebox.showerror("Erro", msg)

    # Detalhamento da aba 4: gestão de usuário
    def _construir_aba_usuarios(self):
        """Método que monta a interface para listagem de funcionários de cadastro"""
        self.pnl_corpo_user=ctk.CTkFrame(self.aba_user,fg_color="transparent")
        self.pnl_corpo_user.pack(fill="both", expand=True,padx=5,pady=5)

        # Container esquerdo - tabela de usuário
        self.pnl_lista_user=ctk.CTkFrame(self.pnl_corpo_user,fg_color="transparent")
        self.pnl_lista_user.pack(side="left", fill="both", expand=True,padx=(0,15))

        self.tabela_usuarios=ttk.Treeview(self.pnl_lista_user, columns=("nome", "login", "papel"), show="headings")
        self.tabela_usuarios.heading("nome",text="Nome do colaborador")
        self.tabela_usuarios.heading("login",text="Login de acesso")
        self.tabela_usuarios.heading("papel",text="Nivel de permissão")

        self.tabela_usuarios.column("nome",width=220, anchor="w")
        self.tabela_usuarios.column("login",width=140, anchor="center")
        self.tabela_usuarios.column("papel",width=140, anchor="center")
        self.tabela_usuarios.pack(fill="both", expand=True)

        # Container direto - formulário de cadastro
        self.pnl_form_user=ctk.CTkFrame(self.pnl_corpo_user, width=280, fg_color=TEMA_CORES["card_claro"], corner_radius=10,border_width=1,border_color="#E0E0E0")
        self.pnl_form_user.pack(side="right", fill="y")
        self.pnl_form_user.pack_propagate(False)
        
        ctk.CTkLabel(self.pnl_form_user, text="👤 Novo colaborador", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=15)

        # IMputs de textp dp formulario de usuario
        ctk.CTkLabel(self.pnl_form_user, text="Nome completo:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w",padx=20)
        self.txt_user_nome=ctk.CTkEntry(self.pnl_form_user,width=240,corner_radius=6)
        self.txt_user_nome.pack(padx=20,pady=(2,10))

        ctk.CTkLabel(self.pnl_form_user, text="Login de acesso:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w",padx=20)
        self.txt_user_login=ctk.CTkEntry(self.pnl_form_user, placeholder_text="ex: Carlos", width=240,corner_radius=6)
        self.txt_user_login.pack(padx=20,pady=(2,10))

        ctk.CTkLabel(self.pnl_form_user, text="Senha:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w",padx=20)
        self.txt_user_senha=ctk.CTkEntry(self.pnl_form_user, placeholder_text="******", show="*", width=240,corner_radius=6)
        self.txt_user_senha.pack(padx=20,pady=(2,10))

        # Menu suspenso (combobox) para escolher as permissões do sistema
        ctk.CTkLabel(self.pnl_form_user, text="Papel/Permissão:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w",padx=20)
        self.cb_user_papel=ctk.CTkComboBox(self.pnl_form_user, values=["Caixa", "Administrador"], state="readonly", width=240)
        self.cb_user_papel.set("Caixa")
        self.cb_user_papel.pack(padx=20,pady=(2,10))

        # Botão para dispensar a criação do usuário
        self.btn_salvar_user=BotaoCustomizado(self.pnl_form_user, text="Cadastrar funcionário", comando=self._cadastrar_usuario_formulario, cor_fundo=TEMA_CORES["primaria"])
        self.btn_salvar_user.pack(fill="x", padx=20,pady=10)

        self.recarregar_tabela_usuarios()
    
    def recarregar_tabela_usuarios(self):
        """Varre o dicionario do controlador de login e preenche a tabela de usuario na tela"""
        for linha in self.tabela_usuarios.get_children():
            self.tabela_usuarios.delete(linha)
        
        for user in self.login_controller.usuarios.values():
            self.tabela_usuarios.insert("","end", values=(user.nome,user.login,user.papel))

    def _cadastrar_usuario_formulario(self):
        """Coleta as strings dos inputs, valida os campos e aciona a criação na model"""
        nome=self.txt_user_nome.get().strip()
        login=self.txt_user_login.get().strip().lower()
        senha=self.txt_user_senha.get().strip()
        papel=self.cb_user_papel.get().strip()

        if not nome or not login or not len(senha)>=4:
            messagebox.showerror("Campos inválidos", "Preencha todos os campos. A senha deve ter no minimo 4 caracteres.")
            return
        
        # Executa o cadastro chamado o controlador especifico
        sucesso, msg=self.login_controller.cadastrar_novo_usuario(nome,login,senha,papel)
        if sucesso:
            messagebox.showinfo("Sucesso",msg)
            # Limpa as caixas de texto do formulario
            self.txt_user_nome.delete(0,"end")
            self.txt_user_login.delete(0,"end")
            self.txt_user_senha.delete(0,"end")
            self.recarregar_tabela_usuarios()
        else:
            messagebox.showerror("Erro no cadastro", msg)
        
    """Detalhamento da aba 5: historico de vendas e relatorios auditaveis"""
    def _construir_aba_relatorios(self):
        """Método que monta o painel de auditoria de vendas antigas e botões de exportação"""
        self.pnl_corpo_rel=ctk.CTkFrame(self.aba_relatorio,fg_color="transparent")
        self.pnl_corpo_rel.pack(fill="both",expand=True,padx=5,pady=5)

        """Painel superior com ações e ferramentas de disparo de arquivo"""
        self.pnl_acoes_rel=ctk.CTkFrame(self.pnl_corpo_rel,height=50, fg_color="transparent")
        self.pnl_acoes_rel.pack(side="top", fill="x", pady=(0,10))

        """Botão para exportar dados brutos em formato CSV para abertura no Excel"""
        self.btn_exportar_csv=BotaoCustomizado(self.pnl_acoes_rel, text="⬇️ Exportar planilha CSV", comando=self._exportar_relatorio_movimentacao, cor_fundo=TEMA_CORES["sucesso"], width=220)
        self.btn_exportar_csv.pack(side="left", padx=5)

        self.btn_cancelar_venda_hist=BotaoCustomizado(self.pnl_corpo_rel, text="🚫 Cancelar venda selecionada", comando=self._cancelar_vendas_historico, cor_fundo=TEMA_CORES["alerta"])
        self.btn_cancelar_venda_hist.pack(side="bottom", fill="x" ,pady=10)

        """Tabela central para exibição detalhada de todo o historico comercial"""
        self.tabela_vendas=ttk.Treeview(self.pnl_corpo_rel, columns=("id","data","operador","bruto","liquido","status"), show="headings")
        self.tabela_vendas.heading("id", text="ID vendas")
        self.tabela_vendas.heading("data", text="Data/Hora")
        self.tabela_vendas.heading("operador", text="Operador")
        self.tabela_vendas.heading("bruto", text="Tot. Bruto")
        self.tabela_vendas.heading("liquido", text="Tot. Liquido")
        self.tabela_vendas.heading("status", text="Status")

        self.tabela_vendas.column("id", width=80, anchor="center")
        self.tabela_vendas.column("data", width=150, anchor="center")
        self.tabela_vendas.column("operador", width=150, anchor="w")
        self.tabela_vendas.column("bruto", width=100, anchor="e")
        self.tabela_vendas.column("liquido", width=100, anchor="e")
        self.tabela_vendas.column("status", width=100, anchor="center")
        self.tabela_vendas.pack(side="top", fill="both", expand=True)

        self.recarregar_tabela_vendas()

    def recarregar_tabela_vendas(self):
        """Recarrega a listagem de notas do historico, posicionando as transações mais recentes no topo"""
        for linha in self.tabela_vendas.get_children():
            self.tabela_vendas.delete(linha)

        """Ordena as vendas em ordem reversa pela string da data (mais recente primeiro)"""
        vendas_ordenadas=sorted(self.venda_controller.vendas.values(), key=lambda v: v.data_hora, reverse=True)

        for v in vendas_ordenadas:
            self.tabela_vendas.insert("", "end", iid=v.id_venda, values=(v.id_venda, v.data_hora,v.nome_caixa, f"R$ {v.valor_bruto:.2f}", f"R$ {v.valor_liquido:.2f}", v.status))
    
    def _cancelar_vendas_historico(self):
        """Identifica a linha selecionada na tabela e dispara o processo de estorno e cancela a venda"""
        selecao=self.tabela_vendas.selection()
        if not selecao:
            messagebox.showinfo("Aviso", "Selecione na tabela abaixo a transação de venda que deseja cancelar")
            return
        
        id_venda=selecao[0]
        confirmar=messagebox.askyesno("Confirmar cancelamento", f"Tem certeza que deseja cancelar a venda #{id_venda}? \n Os produtos voltarão ao estoque fisico.")
        if confirmar:
            sucesso,msg=self.venda_controller.cancelar_venda(id_venda)
            if sucesso:
                messagebox.showinfo("Sucesso", msg)
                self.recarregar_tabela_vendas()
            else:
                messagebox.showerror("Erro", msg)
    
    def _exportar_relatorio_movimentacao(self):
        ''' Chama a rotina analítica para construir e gravar a planilha Excel/CSV'''
        sucesso, resultado = self.relatorio_controller.exportar_vendas_csv()
        if sucesso:
            messagebox.showinfo("Relatório exportado", 
            f"Planilha gerada com sucesso! Salva em:\n{resultado}")
        else:
            messagebox.showerror("Erro operacional", resultado)

    ''' Método centralizado de criação assíncrona das abas'''
    def _ao_alternar_aba(self):
        ''' Gatilho estendido que atualiza dinamicamente as tabelas no exato momento do clique da aba'''
        aba_ativa = self.abas.get()
        if "Dashboard" in aba_ativa:
            self.atualizar_dados_dashboard()
        elif "Catálogo" in aba_ativa:
            ''' Garante que a aba do catálogo monte sua estrutura gráfica na primara execução'''
            if not hasattr(self, "tabela_produtos"):
                self._construir_aba_catalogo()
            self.recarregar_tabela_produtos()
        elif "Estoque" in aba_ativa:
            if not hasattr(self, "tabela_estoque"):
                self._construir_aba_estoque()
            self.recarregar_tabela_estoque()
        elif "Usuário" in aba_ativa:
            if not hasattr(self, "tabela_usuarios"):
                self._construir_aba_usuarios()
            self.recarregar_tabela_usuarios()
        elif "Relatório" in aba_ativa:
            if not hasattr(self, "tabela_vendas"):
                self._construir_aba_relatorios()
            self.recarregar_tabela_vendas()