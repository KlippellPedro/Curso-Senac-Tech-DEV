
import customtkinter as ctk  # Importa a biblioteca CustomTkinter para criar a interface gráfica.
from tkinter import messagebox, filedialog  # Importa caixas de diálogo para mensagens, confirmações e seleção de arquivos.
from datetime import date  # Importa a classe date para trabalhar com datas.
from config import APP_NAME, COLORS, WINDOW_SIZE  # Importa o nome, as cores e o tamanho padrão da janela.
from controllers.crud_controller import CrudController  # Importa o controlador de cadastros.
from controllers.financeiro_controller import FinanceiroController  # Importa o controlador financeiro.
from controllers.matricula_controller import MatriculaController  # Importa o controlador de matrículas.
from controllers.pagamento_controller import PagamentoController  # Importa o controlador de pagamentos.
from controllers.frequencia_controller import FrequenciaController  # Importa o controlador de frequência.
from controllers.aluno_controller import AlunoController  # Importa a ficha consolidada do aluno.
from controllers.venda_controller import VendaController  # Importa as regras de venda e baixa de estoque.
from controllers.relatorio_controller import RelatorioController  # Importa consultas específicas para relatórios.
from controllers.usuario_controller import UsuarioController  # Importa operações de usuário protegidas.
from utils.permissoes import definir_usuario, exigir_permissao, pode_executar  # Importa a autorização centralizada.
from utils.persistencia import Persistencia  # Importa as funções de persistência dos dados.
from utils.backup import criar_backup  # Importa a função que cria cópias de segurança.
from utils.formatador import moeda  # Importa a função que formata valores monetários.
from utils.relatorios import exportar_excel, exportar_pdf  # Importa as funções de exportação de relatórios.
from views.componentes import botao, titulo  # Importa os componentes visuais reutilizáveis.


ENTIDADES = {  # Define as entidades disponíveis para cadastro e gerenciamento.
    "Alunos": ("alunos", ["nome", "cpf", "telefone", "email", "data_nascimento", "contato_emergencia", "status"], ["nome"]),  # Define os campos dos alunos e exige o nome.
    "Professores": ("professores", ["nome", "telefone", "email", "especialidade", "status"], ["nome"]),  # Define os campos dos professores e exige o nome.
    "Modalidades": ("modalidades", ["nome", "descricao", "professor", "status"], ["nome"]),  # Define os campos das modalidades e exige o nome.
    "Planos": ("planos", ["nome", "modalidade", "valor", "duracao_dias", "descricao"], ["nome", "valor"]),  # Define os campos dos planos e exige nome e valor.
    "Matrículas": ("matriculas", ["aluno_id", "aluno_nome", "plano_id", "plano_nome", "modalidade", "data_inicio", "data_fim", "valor_plano", "status"], ["aluno_id", "plano_id"]),  # Define os campos das matrículas e exige os IDs do aluno e do plano.
    "Pagamentos": ("pagamentos", ["matricula_id", "aluno_id", "aluno_nome", "descricao", "valor", "valor_pago", "vencimento", "data_pagamento", "forma_pagamento", "status"], ["aluno_nome", "valor"]),  # Define os campos dos pagamentos e exige aluno e valor.
    "Despesas": ("despesas", ["descricao", "categoria", "valor", "valor_pago", "vencimento", "data_pagamento", "status"], ["descricao", "valor"]),  # Define os campos das despesas e exige descrição e valor.
    "Frequência": ("frequencias", ["aluno_id", "aluno_nome", "modalidade", "data", "horario", "turma", "presenca"], ["aluno_id", "data"]),  # Define os campos da frequência e exige aluno e data.
    "Produtos/Estoque": ("produtos", ["nome", "categoria", "quantidade", "estoque_minimo", "custo", "preco_venda"], ["nome"]),  # Define os campos dos produtos e exige o nome.
    "Vendas": ("vendas", ["produto", "quantidade", "valor_total", "data", "forma_pagamento"], ["produto", "quantidade"]),  # Define os campos das vendas e exige produto e quantidade.
}  # Finaliza a configuração das entidades.


PERFIS_PERMITIDOS = {  # Define as funcionalidades permitidas para cada perfil.
    "Administrador": set(ENTIDADES.keys()) | {"Dashboard", "Financeiro", "Relatórios", "Usuários", "Fechamento de caixa", "Matrícula rápida", "Pagamento parcial", "Presença rápida", "Ficha do aluno"},  # Permite ao administrador acessar todos os cadastros e menus administrativos.
    "Recepção": {"Dashboard", "Alunos", "Matrículas", "Pagamentos", "Frequência", "Matrícula rápida", "Pagamento parcial", "Presença rápida", "Ficha do aluno"},  # Permite à recepção acessar as funções de atendimento.
    "Professor": {"Dashboard", "Alunos", "Frequência", "Presença rápida"},  # Permite ao professor consultar alunos e registrar frequência.
}  # Finaliza a configuração de permissões.


class TelaAdmin(ctk.CTkToplevel):  # Define a janela administrativa como uma janela secundária do CustomTkinter.
    def __init__(self, tela_login, usuario):  # Inicializa a janela e recebe a tela de login e os dados do usuário.
        super().__init__(tela_login)  # Inicializa a janela secundária vinculada à tela de login.
        self.tela_login = tela_login  # Armazena a referência à tela de login.
        self.usuario = usuario  # Armazena os dados do usuário autenticado.
        definir_usuario(usuario)  # Registra a sessão para que os controladores também validem as permissões.
        self.perfil = usuario.get("perfil", "Recepção")  # Obtém o perfil do usuário ou utiliza Recepção como padrão.
        self.title(APP_NAME)  # Define o título da janela.
        self.geometry(WINDOW_SIZE)  # Define o tamanho inicial da janela.
        self.minsize(1050, 680)  # Define o tamanho mínimo permitido.
        self.configure(fg_color=COLORS["background"])  # Define a cor de fundo.
        self.protocol("WM_DELETE_WINDOW", self.sair)  # Chama o método sair quando a janela for fechada.
        self.sidebar = ctk.CTkFrame(self, width=225, fg_color=COLORS["panel"], corner_radius=0)  # Cria o menu lateral.
        self.sidebar.pack(side="left", fill="y")  # Posiciona o menu lateral à esquerda.
        ctk.CTkLabel(self.sidebar, text="CT FIGHT", font=ctk.CTkFont(size=26, weight="bold"),  # Cria o título do sistema no menu lateral.
                     text_color=COLORS["primary"]).pack(pady=(20, 2))  # Define a cor e o espaçamento do título.
        ctk.CTkLabel(self.sidebar, text=f"PERFIL: {self.perfil.upper()}", text_color=COLORS["muted"]).pack(pady=(0, 16))  # Exibe o perfil do usuário em letras maiúsculas.
        self.area = ctk.CTkFrame(self, fg_color=COLORS["background"], corner_radius=0)  # Cria a área principal das telas.
        self.area.pack(side="right", fill="both", expand=True, padx=18, pady=18)  # Posiciona a área principal e permite sua expansão.
        menus = ["Dashboard"] + list(ENTIDADES.keys()) + ["Financeiro", "Fechamento de caixa", "Matrícula rápida", "Pagamento parcial", "Presença rápida", "Ficha do aluno", "Relatórios", "Usuários"]  # Monta a lista completa de menus.
        permitidos = PERFIS_PERMITIDOS.get(self.perfil, PERFIS_PERMITIDOS["Recepção"])  # Obtém os menus permitidos para o perfil.
        for nome in menus:  # Percorre todos os menus disponíveis.
            if nome in permitidos:  # Verifica se o usuário pode acessar o menu atual.
                acao = self.dashboard if nome == "Dashboard" else (  # Define o método do painel quando o menu for Dashboard.
                    (lambda n=nome: self.abrir_crud(n)) if nome in ENTIDADES else  # Associa as entidades ao método genérico de cadastro.
                    {"Financeiro": self.financeiro, "Fechamento de caixa": self.fechamento_caixa,  # Associa o menu financeiro ao método correspondente.
                     "Matrícula rápida": self.matricula_rapida, "Pagamento parcial": self.pagamento_parcial,  # Associa os menus de matrícula e pagamento.
                     "Presença rápida": self.presenca_rapida, "Ficha do aluno": self.ficha_aluno, "Relatórios": self.relatorios,  # Associa os menus de frequência, ficha e relatórios.
                     "Usuários": self.usuarios}[nome])  # Obtém o método correspondente ao menu selecionado.
                botao(self.sidebar, nome, acao, cor=COLORS["panel_light"] if nome != "Dashboard" else None).pack(fill="x", padx=12, pady=2)  # Cria e posiciona o botão do menu.
        if self.perfil == "Administrador":
            botao(self.sidebar, "Backup manual", self.backup, cor=COLORS["panel_light"]).pack(side="bottom", fill="x", padx=12, pady=(3, 8))  # Exibe backup somente ao administrador.
        botao(self.sidebar, "Sair", self.sair, cor=COLORS["danger"]).pack(side="bottom", fill="x", padx=12, pady=3)  # Cria o botão de saída.
        self.dashboard()  # Exibe o painel inicial.

    def limpar_area(self):  # Define o método que limpa a área principal.
        for widget in self.area.winfo_children():  # Percorre todos os componentes da área principal.
            widget.destroy()  # Remove cada componente da interface.

    def dashboard(self):  # Define o painel inicial com os indicadores do sistema.
        self.limpar_area()  # Limpa a tela atual.
        titulo(self.area, "Painel de controle").pack(fill="x", pady=(8, 18))  # Exibe o título do painel.
        resumo = FinanceiroController().resumo() if self.perfil == "Administrador" else {
            "alunos": len(Persistencia.listar("alunos")),
            "matriculas": sum(1 for m in Persistencia.listar("matriculas") if str(m.get("status", "")).casefold() in ("ativa", "ativo")),
            "recebimentos": 0, "despesas": 0, "saldo": 0, "pendente": 0,
        }  # Perfis não administrativos veem apenas indicadores operacionais, sem valores financeiros.
        cards = ctk.CTkFrame(self.area, fg_color="transparent")  # Cria um contêiner transparente para os cartões.
        cards.pack(fill="x")  # Posiciona os cartões.
        dados = [("Alunos cadastrados", str(resumo["alunos"])), ("Matrículas ativas", str(resumo["matriculas"]))]  # Indicadores operacionais disponíveis a todos os perfis.
        if self.perfil == "Administrador":
            dados += [("Recebimentos no mês", moeda(resumo["recebimentos"])), ("Despesas pagas no mês", moeda(resumo["despesas"])),
                      ("Saldo do período", moeda(resumo["saldo"])), ("Saldo de cobranças abertas", moeda(resumo["pendente"]))]  # Indicadores financeiros exclusivos do administrador.
        for i, (rotulo, valor) in enumerate(dados):  # Percorre cada indicador com seu índice, rótulo e valor.
            card = ctk.CTkFrame(cards, fg_color=COLORS["panel"], corner_radius=12)  # Cria um cartão visual.
            card.grid(row=i//2, column=i%2, padx=8, pady=8, sticky="nsew")  # Organiza os cartões em duas colunas.
            ctk.CTkLabel(card, text=rotulo, text_color=COLORS["muted"]).pack(anchor="w", padx=18, pady=(16, 4))  # Exibe o rótulo do indicador.
            ctk.CTkLabel(card, text=valor, font=ctk.CTkFont(size=22, weight="bold"),  # Cria o texto do valor em destaque.
                         text_color=COLORS["primary"]).pack(anchor="w", padx=18, pady=(0, 16))  # Define a cor e o espaçamento do valor.
        cards.grid_columnconfigure(0, weight=1)  # Permite que a primeira coluna se expanda.
        cards.grid_columnconfigure(1, weight=1)  # Permite que a segunda coluna se expanda.
        ctk.CTkLabel(self.area, text=f"Bem-vindo(a), {self.usuario.get('nome', self.usuario.get('usuario', 'usuário'))}.",  # Exibe o nome ou usuário da pessoa autenticada.
                     text_color=COLORS["muted"]).pack(anchor="w", padx=10, pady=20)  # Posiciona a mensagem de boas-vindas.

    def abrir_crud(self, nome):  # Abre a tela de gerenciamento de uma entidade.
        self.limpar_area()  # Limpa a tela anterior.
        arquivo, campos, obrigatorios = ENTIDADES[nome]  # Obtém a tabela, os campos e os campos obrigatórios.
        controller = CrudController(arquivo, campos, obrigatorios)  # Cria o controlador de cadastro da entidade.
        titulo(self.area, nome).pack(fill="x", pady=(4, 12))  # Exibe o título da entidade.
        barra = ctk.CTkFrame(self.area, fg_color="transparent")  # Cria a barra de pesquisa e ações.
        barra.pack(fill="x", pady=5)  # Posiciona a barra horizontal.
        busca = ctk.CTkEntry(barra, placeholder_text="Buscar por qualquer campo...", width=250)  # Cria o campo de pesquisa.
        busca.pack(side="left", padx=(0, 8))  # Posiciona o campo à esquerda.
        lista = ctk.CTkScrollableFrame(self.area, fg_color=COLORS["panel"])  # Cria uma lista rolável de registros.
        lista.pack(fill="both", expand=True, pady=10)  # Faz a lista ocupar o espaço disponível.
        selecionado = {"id": None}  # Guarda o ID do registro selecionado.
        self._var_selecao = ctk.StringVar(value="")  # Armazena a seleção dos botões de opção.

        def preencher(filtro=""):  # Define a função que monta e filtra a lista de registros.
            for widget in lista.winfo_children():  # Percorre os componentes existentes na lista.
                widget.destroy()  # Remove os componentes antes de atualizar a listagem.
            selecionado["id"] = None  # Limpa o ID anteriormente selecionado.
            self._var_selecao.set("")  # Limpa a seleção visual.
            registros = controller.listar()  # Obtém os registros cadastrados.
            filtro = filtro.lower().strip()  # Normaliza o texto de pesquisa.
            registros = [r for r in registros if filtro in " ".join(str(v) for v in r.values()).lower()]  # Filtra registros que contenham o texto pesquisado.
            cab = ctk.CTkFrame(lista, fg_color=COLORS["panel_light"])  # Cria o cabeçalho da tabela visual.
            cab.pack(fill="x", pady=2)  # Posiciona o cabeçalho.
            ctk.CTkLabel(cab, text="ID", width=45, anchor="w").pack(side="left", padx=5)  # Cria o título da coluna de IDs.
            for campo in campos[:4]:  # Percorre os quatro primeiros campos da entidade.
                ctk.CTkLabel(cab, text=campo.replace("_", " ").title(), width=135, anchor="w").pack(side="left", padx=3)  # Exibe o título de cada campo.
            ctk.CTkLabel(cab, text="Selecionar", width=85).pack(side="right", padx=4)  # Cria o título da coluna de seleção.
            for reg in registros:  # Percorre os registros encontrados.
                linha = ctk.CTkFrame(lista, fg_color=COLORS["panel_light"] if int(reg.get("id", 0)) % 2 == 0 else COLORS["panel"])  # Alterna a cor de fundo das linhas.
                linha.pack(fill="x", pady=1)  # Posiciona a linha do registro.
                ctk.CTkLabel(linha, text=str(reg.get("id")), width=45, anchor="w").pack(side="left", padx=5)  # Exibe o ID do registro.
                for campo in campos[:4]:  # Percorre os campos que serão apresentados.
                    ctk.CTkLabel(linha, text=str(reg.get(campo, ""))[:20], width=135, anchor="w").pack(side="left", padx=3)  # Exibe o valor de cada campo, limitado a 20 caracteres.
                ctk.CTkRadioButton(linha, text="", value=str(reg["id"]), variable=self._var_selecao,  # Cria um botão de opção para selecionar o registro.
                                   command=lambda rid=reg["id"]: selecionado.update(id=rid)).pack(side="right", padx=25)  # Guarda o ID quando o registro for selecionado.
            if not registros:  # Verifica se a lista está vazia.
                ctk.CTkLabel(lista, text="Nenhum registro encontrado.").pack(pady=20)  # Exibe uma mensagem quando não há resultados.

        def editar():  # Define a função de edição.
            if nome == "Vendas":
                messagebox.showinfo("Venda registrada", "Para corrigir uma venda, exclua-a para estornar o estoque e registre a venda novamente.")
                return
            rid = selecionado["id"]  # Obtém o ID selecionado.
            if not rid:  # Verifica se nenhum registro foi selecionado.
                messagebox.showinfo("Seleção", "Selecione um registro na lista.")  # Solicita a seleção de um registro.
                return  # Interrompe a edição.
            registro = next((r for r in controller.listar() if int(r["id"]) == int(rid)), None)  # Localiza o registro pelo ID.
            self.formulario(nome, registro, lambda: preencher(busca.get()))  # Abre o formulário e atualiza a lista após salvar.

        def excluir():  # Define a função de exclusão.
            rid = selecionado["id"]  # Obtém o ID selecionado.
            if not rid:  # Verifica se existe uma seleção.
                messagebox.showinfo("Seleção", "Selecione um registro na lista.")  # Informa que um registro precisa ser selecionado.
                return  # Interrompe a exclusão.
            # Define os vínculos que impedem a exclusão de registros ainda utilizados.
            relacionamentos = {
                "Alunos": [("matriculas", "aluno_id"), ("pagamentos", "aluno_id"), ("frequencias", "aluno_id")],
                "Planos": [("matriculas", "plano_id")],
                "Matrículas": [("pagamentos", "matricula_id")],
                "Modalidades": [("planos", "modalidade"), ("frequencias", "modalidade")],
                "Professores": [("modalidades", "professor")],
                "Produtos/Estoque": [("vendas", "produto")],
            }
            registro_alvo = next((r for r in controller.listar() if str(r.get("id")) == str(rid)), {})
            vinculos = []
            for arquivo_relacionado, campo_relacionado in relacionamentos.get(nome, []):
                for item_relacionado in Persistencia.listar(arquivo_relacionado):
                    valor_relacionado = item_relacionado.get(campo_relacionado)
                    corresponde = str(valor_relacionado) == str(rid)
                    # Modalidades, professores e produtos são vinculados pelo nome nos registros atuais.
                    if campo_relacionado in ("modalidade", "professor", "produto"):
                        corresponde = str(valor_relacionado or "").casefold() == str(registro_alvo.get("nome", "")).casefold()
                    if corresponde:
                        vinculos.append(arquivo_relacionado)
                        break
            if vinculos:
                messagebox.showerror(
                    "Registro vinculado",
                    "Este cadastro não pode ser excluído porque está relacionado a outros registros: "
                    + ", ".join(sorted(set(vinculos)))
                    + ". Altere ou remova os vínculos antes de excluir."
                )
                return
            if messagebox.askyesno("Confirmar exclusão", "Deseja excluir este registro?"):  # Solicita confirmação antes de excluir.
                controller.excluir(rid)  # Solicita ao controlador a exclusão do registro.
                preencher(busca.get())  # Atualiza a lista preservando a pesquisa atual.

        botao(barra, "Buscar", lambda: preencher(busca.get()), cor=COLORS["panel_light"]).pack(side="left", padx=3)  # Cria o botão de pesquisa.
        if pode_executar(arquivo, "criar") and nome != "Vendas":
            botao(barra, "Novo cadastro", lambda: self.formulario(nome, None, lambda: preencher(busca.get()))).pack(side="right", padx=3)  # Exibe novo cadastro somente quando permitido.
        elif pode_executar(arquivo, "criar") and nome == "Vendas":
            botao(barra, "Registrar venda", lambda: self.formulario(nome, None, lambda: preencher(busca.get()))).pack(side="right", padx=3)  # Vendas sempre passam pelo controlador de estoque.
        if pode_executar(arquivo, "editar") and nome != "Vendas":
            botao(barra, "Editar", editar, cor=COLORS["panel_light"]).pack(side="right", padx=3)  # Exibe edição somente quando permitido.
        if pode_executar(arquivo, "excluir"):
            botao(barra, "Excluir", excluir, cor=COLORS["danger"]).pack(side="right", padx=3)  # Exibe exclusão somente quando permitido.
        preencher()  # Exibe os registros quando a tela é aberta.

    def formulario(self, nome, registro, ao_salvar):  # Abre o formulário de cadastro ou edição.
        arquivo, campos, obrigatorios = ENTIDADES[nome]  # Obtém a configuração da entidade.
        controller = CrudController(arquivo, campos, obrigatorios)  # Cria o controlador de persistência dos registros.
        registro = registro or {}  # Garante que o formulário trabalhe com um dicionário, mesmo em um novo cadastro.

        # Define quais campos devem aparecer em cada formulário para evitar digitação de dados derivados.
        campos_visiveis = {
            "Matrículas": ["aluno_id", "plano_id", "data_inicio", "status"] if registro else ["aluno_id", "plano_id", "data_inicio"],
            "Pagamentos": ["matricula_id", "descricao", "valor", "valor_pago", "vencimento", "data_pagamento", "forma_pagamento", "status"],
            "Frequência": ["aluno_id", "modalidade", "data", "horario", "turma", "presenca"],
            "Vendas": ["produto", "quantidade", "data", "forma_pagamento"],
        }
        campos_form = campos_visiveis.get(nome, campos)  # Utiliza campos específicos ou todos os campos configurados.

        janela = ctk.CTkToplevel(self)  # Cria a janela do formulário.
        janela.title(("Editar " if registro else "Novo cadastro - ") + nome)  # Define o título conforme a operação.
        janela.geometry("560x720")  # Define o tamanho da janela.
        janela.transient(self)  # Vincula visualmente a janela à janela administrativa.
        janela.grab_set()  # Torna o formulário modal.
        ctk.CTkLabel(janela, text=("Editar " if registro else "Novo cadastro: ") + nome,
                     font=ctk.CTkFont(size=22, weight="bold")).pack(pady=14)  # Exibe o título.
        formulario = ctk.CTkScrollableFrame(janela)  # Cria uma área rolável para os campos.
        formulario.pack(fill="both", expand=True, padx=18, pady=8)  # Posiciona a área dos campos.

        entradas = {}  # Guarda os componentes de entrada.
        escolhas = {}  # Guarda os mapas que relacionam o texto exibido ao registro real.
        alunos = Persistencia.listar("alunos")  # Carrega os alunos para os campos relacionais.
        planos = Persistencia.listar("planos")  # Carrega os planos para os campos relacionais.
        matriculas = Persistencia.listar("matriculas")  # Carrega as matrículas para os campos relacionais.
        modalidades = Persistencia.listar("modalidades")  # Carrega as modalidades cadastradas.
        professores = Persistencia.listar("professores")  # Carrega os professores cadastrados.
        produtos = Persistencia.listar("produtos")  # Carrega os produtos cadastrados.

        def opcoes_por_id(registros, campo_nome="nome", incluir_legado=None):
            """Cria opções legíveis que apontam para registros por ID."""
            mapa = {}
            for item in registros:
                identificador = item.get("id")
                descricao = item.get(campo_nome, "Sem nome")
                extra = f" | CPF: {item.get('cpf')}" if item.get("cpf") else ""
                rotulo = f"{identificador} - {descricao}{extra}"
                mapa[rotulo] = item
            if incluir_legado:
                valor_antigo = incluir_legado
                if not any(str(item.get("id")) == str(valor_antigo) for item in registros):
                    rotulo = f"{valor_antigo} - vínculo antigo não localizado"
                    mapa[rotulo] = {"id": valor_antigo, "nome": "Vínculo antigo não localizado"}
            return mapa

        mapa_alunos = opcoes_por_id(alunos, incluir_legado=registro.get("aluno_id"))
        mapa_planos = {
            f"{p.get('id')} - {p.get('nome', 'Plano')} | {p.get('modalidade', 'Modalidade')} | R$ {p.get('valor', '0')} | {p.get('duracao_dias', 30)} dias": p
            for p in planos
        }
        if registro.get("plano_id") and not any(str(p.get("id")) == str(registro.get("plano_id")) for p in planos):
            mapa_planos[f"{registro.get('plano_id')} - vínculo antigo não localizado"] = {
                "id": registro.get("plano_id"), "nome": "Vínculo antigo não localizado"
            }
        mapa_matriculas = {
            f"{m.get('id')} - {m.get('aluno_nome', 'Aluno')} | {m.get('plano_nome', 'Plano')} | {m.get('data_inicio', '')}": m
            for m in matriculas
        }
        if registro.get("matricula_id") and not any(str(m.get("id")) == str(registro.get("matricula_id")) for m in matriculas):
            mapa_matriculas[f"{registro.get('matricula_id')} - vínculo antigo não localizado"] = {
                "id": registro.get("matricula_id"), "nome": "Vínculo antigo não localizado"
            }
        if not mapa_alunos:
            mapa_alunos = {"Cadastre alunos primeiro": {"id": "", "nome": ""}}
        if not mapa_planos:
            mapa_planos = {"Cadastre planos primeiro": {"id": "", "nome": ""}}
        if not mapa_matriculas:
            mapa_matriculas = {"Cadastre matrículas primeiro": {"id": "", "nome": ""}}

        # Define os campos que utilizam listas suspensas em vez de entrada de texto livre.
        for campo in campos_form:
            ctk.CTkLabel(formulario, text=campo.replace("_", " ").title(), anchor="w").pack(fill="x", pady=(8, 2))
            entrada = None
            opcoes = None

            if campo == "aluno_id":
                opcoes = mapa_alunos
            elif campo == "plano_id":
                opcoes = mapa_planos
            elif campo == "matricula_id":
                opcoes = mapa_matriculas
            elif campo == "modalidade" and nome in ("Planos", "Frequência"):
                nomes = [m.get("nome", "") for m in modalidades if m.get("nome")]
                valor_atual = str(registro.get(campo, "") or "")
                valores = list(dict.fromkeys((["Todas"] if nome == "Planos" else []) + nomes + ([valor_atual] if valor_atual else [])))
                opcoes = {valor: valor for valor in valores}
                if not opcoes:
                    opcoes = {"": ""}
            elif campo == "professor" and nome == "Modalidades":
                nomes = [p.get("nome", "") for p in professores if p.get("nome")]
                valor_atual = str(registro.get(campo, "") or "")
                valores = list(dict.fromkeys(["Não definido"] + nomes + ([valor_atual] if valor_atual else [])))
                opcoes = {valor: ("" if valor == "Não definido" else valor) for valor in valores}
            elif campo == "produto" and nome == "Vendas":
                opcoes = {f"{p.get('nome', 'Produto')} | estoque: {p.get('quantidade', 0)} | R$ {p.get('preco_venda', 0)}": p.get("nome", "") for p in produtos if p.get("nome")}
                valor_atual = str(registro.get(campo, "") or "")
                if valor_atual and not any(str(v) == valor_atual for v in opcoes.values()):
                    opcoes[f"{valor_atual} | vínculo antigo"] = valor_atual
                if not opcoes:
                    opcoes = {"Cadastre produtos primeiro": ""}
            elif campo == "presenca":
                opcoes = {"Presente": "Presente", "Falta": "Falta"}
                valor_atual = str(registro.get(campo, "") or "")
                if valor_atual and valor_atual not in opcoes:
                    opcoes[valor_atual] = valor_atual
            elif campo == "forma_pagamento":
                formas = ["Pix", "Dinheiro", "Cartão de débito", "Cartão de crédito", "Transferência", "Outro"]
                valor_atual = str(registro.get(campo, "") or "")
                valores = list(dict.fromkeys(formas + ([valor_atual] if valor_atual else [])))
                opcoes = {valor: valor for valor in valores}
            elif campo == "status":
                status_por_entidade = {
                    "Alunos": ["Ativo", "Inativo"],
                    "Professores": ["Ativo", "Inativo"],
                    "Modalidades": ["Ativo", "Inativo"],
                    "Matrículas": ["Ativa", "Inativa", "Cancelada", "Encerrada"],
                    "Pagamentos": ["Pendente", "Parcial", "Pago", "Atrasado", "Cancelado"],
                    "Despesas": ["Pendente", "Parcial", "Pago", "Atrasado", "Cancelado"],
                }
                valores = status_por_entidade.get(nome, [])
                valor_atual = str(registro.get(campo, "") or "")
                valores = list(dict.fromkeys(valores + ([valor_atual] if valor_atual else [])))
                if valores:
                    opcoes = {valor: valor for valor in valores}

            if opcoes is not None:
                valores_combo = list(opcoes.keys())
                entrada = ctk.CTkComboBox(formulario, values=valores_combo, height=36)
                entrada.pack(fill="x", pady=(0, 4))
                escolhas[campo] = opcoes

                valor_atual = registro.get(campo, "")
                selecao = None
                if campo in ("aluno_id", "plano_id", "matricula_id"):
                    for rotulo, item in opcoes.items():
                        if str(item.get("id")) == str(valor_atual):
                            selecao = rotulo
                            break
                else:
                    for rotulo, valor_real in opcoes.items():
                        if str(valor_real) == str(valor_atual):
                            selecao = rotulo
                            break
                if (campo in ("aluno_id", "plano_id", "matricula_id", "produto") and not registro):
                    # Obriga a seleção explícita para não matricular ou cobrar o primeiro item por engano.
                    entrada.set("")
                elif selecao is not None:
                    entrada.set(selecao)
                elif valores_combo:
                    entrada.set(valores_combo[0])

                # Ao editar uma matrícula, os vínculos não podem ser trocados livremente,
                # pois isso poderia deixar cobranças antigas associadas a outro aluno/plano.
                if nome == "Matrículas" and registro and campo in ("aluno_id", "plano_id"):
                    entrada.configure(state="disabled")
            else:
                valor_inicial = registro.get(campo, "")
                if campo == "data_inicio" and nome == "Matrículas" and not registro:
                    valor_inicial = date.today().isoformat()
                if campo == "status" and nome == "Matrículas":
                    entrada = ctk.CTkComboBox(formulario, values=["Ativa", "Inativa", "Cancelada", "Encerrada"], height=36)
                    entrada.pack(fill="x", pady=(0, 4))
                    entrada.set(str(valor_inicial or "Ativa"))
                else:
                    entrada = ctk.CTkEntry(formulario, placeholder_text=f"Informe {campo.replace('_', ' ')}", height=36)
                    entrada.pack(fill="x", pady=(0, 4))
                    entrada.insert(0, str(valor_inicial or ""))

                # A data inicial também fica bloqueada na edição para preservar a vigência e as cobranças já geradas.
                if nome == "Matrículas" and registro and campo == "data_inicio":
                    entrada.configure(state="disabled")

            entradas[campo] = entrada

        if nome == "Matrículas":
            aviso = "Selecione um aluno e um plano cadastrados. O sistema preencherá os dados relacionados e gerará a primeira cobrança."
            if registro:
                aviso = "Os vínculos de aluno/plano e a data inicial ficam bloqueados para preservar o histórico financeiro. Altere apenas o status."
            ctk.CTkLabel(formulario, text=aviso, wraplength=480, text_color=COLORS["muted"]).pack(fill="x", pady=8)
        elif nome in ("Pagamentos", "Frequência"):
            ctk.CTkLabel(formulario, text="Os dados do aluno serão obtidos automaticamente a partir do vínculo selecionado.",
                         wraplength=480, text_color=COLORS["muted"]).pack(fill="x", pady=8)

        def salvar():
            try:
                dados = {}
                for campo, entrada in entradas.items():
                    if campo in ("aluno_id", "plano_id", "matricula_id"):
                        item = escolhas[campo].get(entrada.get())
                        if not item:
                            raise ValueError(f"Selecione um registro válido para {campo.replace('_', ' ')}.")
                        dados[campo] = item.get("id")
                    elif campo in escolhas:
                        dados[campo] = escolhas[campo].get(entrada.get(), entrada.get())
                    else:
                        try:
                            valor = entrada.get().strip()
                        except Exception:
                            valor = ""
                        # Campos bloqueados durante a edição mantêm o valor original.
                        if nome == "Matrículas" and registro and campo == "data_inicio":
                            valor = registro.get(campo, "")
                        dados[campo] = valor

                if nome == "Matrículas" and not registro:
                    # Cria a matrícula pelo controlador específico para gerar vigência e primeira cobrança.
                    MatriculaController().criar({
                        "aluno_id": dados.get("aluno_id"),
                        "plano_id": dados.get("plano_id"),
                        "data_inicio": dados.get("data_inicio") or date.today().isoformat(),
                    })
                elif nome == "Matrículas" and registro:
                    # Na edição, apenas o status é alterado para não modificar os vínculos financeiros existentes.
                    registro_atualizado = dict(registro)
                    registro_atualizado["status"] = dados.get("status", registro.get("status", "Ativa"))
                    Persistencia.atualizar("matriculas", registro["id"], registro_atualizado)
                else:
                    if nome == "Pagamentos":
                        matricula = next((m for m in matriculas if str(m.get("id")) == str(dados.get("matricula_id"))), None)
                        if not matricula:
                            raise ValueError("Selecione uma matrícula válida para vincular a cobrança.")
                        dados["aluno_id"] = matricula.get("aluno_id")
                        dados["aluno_nome"] = matricula.get("aluno_nome", "")
                    elif nome == "Frequência":
                        aluno_selecionado = next((a for a in alunos if str(a.get("id")) == str(dados.get("aluno_id"))), None)
                        if not aluno_selecionado:
                            raise ValueError("Selecione um aluno cadastrado.")
                        dados["aluno_nome"] = aluno_selecionado.get("nome", "")
                    controller.salvar(registro.get("id") if registro else None, dados)

            except (ValueError, TypeError) as erro:
                messagebox.showerror("Validação", str(erro), parent=janela)
                return
            except Exception as erro:
                messagebox.showerror("Erro", f"Não foi possível salvar o cadastro: {erro}", parent=janela)
                return

            messagebox.showinfo("Sucesso", "Cadastro salvo.", parent=janela)
            janela.destroy()
            ao_salvar()

        botao(janela, "Salvar cadastro", salvar).pack(fill="x", padx=18, pady=16)
    def matricula_rapida(self):  # Define a tela para realizar uma matrícula rapidamente.
        self.limpar_area()  # Limpa a tela anterior.
        titulo(self.area, "Nova matrícula").pack(fill="x", pady=10)  # Exibe o título da tela.
        form = ctk.CTkFrame(self.area, fg_color=COLORS["panel"])  # Cria um painel para os campos da matrícula.
        form.pack(fill="x", padx=8, pady=8)  # Posiciona o painel.
        alunos = Persistencia.listar("alunos")  # Obtém os alunos cadastrados.
        planos = Persistencia.listar("planos")  # Obtém os planos cadastrados.
        aluno_map = {f"{a['id']} - {a.get('nome','')}": a for a in alunos}  # Relaciona cada opção de aluno ao registro correspondente.
        plano_map = {f"{p['id']} - {p.get('nome','')} | {p.get('modalidade','')} | R$ {p.get('valor','0')} | {p.get('duracao_dias',30)} dias": p for p in planos}  # Exibe plano, modalidade, valor e duração.
        ctk.CTkLabel(form, text="Aluno").pack(anchor="w", padx=14, pady=(12, 2))  # Exibe o rótulo do aluno.
        aluno_box = ctk.CTkComboBox(form, values=list(aluno_map) or ["Cadastre alunos primeiro"], width=500)  # Cria a lista suspensa de alunos.
        aluno_box.pack(anchor="w", padx=14)  # Posiciona a lista de alunos.
        aluno_box.set("")  # Evita selecionar automaticamente o primeiro aluno.
        ctk.CTkLabel(form, text="Plano").pack(anchor="w", padx=14, pady=(12, 2))  # Exibe o rótulo do plano.
        plano_box = ctk.CTkComboBox(form, values=list(plano_map) or ["Cadastre planos primeiro"], width=500)  # Cria a lista suspensa de planos.
        plano_box.pack(anchor="w", padx=14)  # Posiciona a lista de planos.
        plano_box.set("")  # Evita selecionar automaticamente o primeiro plano.
        ctk.CTkLabel(form, text="Data de início (AAAA-MM-DD; em branco = hoje)").pack(anchor="w", padx=14, pady=(12, 2))  # Orienta sobre o formato da data.
        inicio = ctk.CTkEntry(form, width=500, placeholder_text=date.today().isoformat())  # Cria o campo de data e sugere a data atual.
        inicio.pack(anchor="w", padx=14, pady=(0, 12))  # Posiciona o campo da data.

        def criar():  # Define a função que cria a matrícula.
            try:  # Inicia o tratamento de erros.
                aluno = aluno_map.get(aluno_box.get())  # Obtém o aluno selecionado.
                plano = plano_map.get(plano_box.get())  # Obtém o plano selecionado.
                if not aluno or not plano:  # Verifica se os dados selecionados são válidos.
                    raise ValueError("Cadastre e selecione um aluno e um plano.")  # Gera um erro se faltar aluno ou plano.
                matricula = MatriculaController().criar({  # Solicita ao controlador a criação da matrícula.
                    "aluno_id": aluno["id"], "plano_id": plano["id"], "data_inicio": inicio.get().strip()  # Envia o ID do aluno, o ID do plano e a data inicial.
                })  # Finaliza a chamada do método de criação.
                messagebox.showinfo("Matrícula criada",  # Abre uma mensagem de confirmação.
                    f"Matrícula #{matricula['id']} criada.\nVigência: {matricula['data_inicio']} a {matricula['data_fim']}\nPrimeira cobrança gerada como pendente.")  # Exibe o ID, a vigência e a informação da cobrança.
                self.dashboard()  # Retorna ao painel principal.
            except Exception as erro:  # Captura erros ocorridos durante a criação.
                messagebox.showerror("Não foi possível matricular", str(erro))  # Exibe a mensagem de erro.

        botao(form, "Criar matrícula e gerar cobrança", criar).pack(anchor="w", padx=14, pady=16)  # Cria o botão de matrícula.

    def pagamento_parcial(self):  # Define a tela de registro de pagamentos.
        self.limpar_area()  # Limpa a tela atual.
        titulo(self.area, "Registrar pagamento").pack(fill="x", pady=10)  # Exibe o título da tela.
        PagamentoController().atualizar_inadimplencia()  # Atualiza a situação das cobranças em atraso.
        pagamentos = PagamentoController().listar()  # Obtém a lista de cobranças e pagamentos.
        abertos = [p for p in pagamentos if p.get("status") not in ("Pago", "Cancelado")]  # Seleciona cobranças que ainda não estão pagas nem canceladas.
        mapa = {f"{p['id']} - {p.get('aluno_nome','')} | saldo R$ {round(float(p.get('valor',0))-float(p.get('valor_pago',0)),2):.2f} | {p.get('status')}": p for p in abertos}  # Cria opções com aluno, saldo devedor e situação.
        ctk.CTkLabel(self.area, text="Cobrança").pack(anchor="w", padx=12, pady=(10, 2))  # Exibe o rótulo da cobrança.
        escolha = ctk.CTkComboBox(self.area, values=list(mapa) or ["Nenhuma cobrança em aberto"], width=650)  # Cria a lista de cobranças em aberto.
        escolha.pack(anchor="w", padx=12)  # Posiciona a lista de cobranças.
        ctk.CTkLabel(self.area, text="Valor recebido (pode ser parcial)").pack(anchor="w", padx=12, pady=(12, 2))  # Informa que o pagamento pode ser parcial.
        valor = ctk.CTkEntry(self.area, width=300, placeholder_text="Ex.: 50,00")  # Cria o campo para informar o valor recebido.
        valor.pack(anchor="w", padx=12)  # Posiciona o campo de valor.
        ctk.CTkLabel(self.area, text="Forma de pagamento").pack(anchor="w", padx=12, pady=(12, 2))  # Exibe o rótulo da forma de pagamento.
        forma = ctk.CTkComboBox(self.area, values=["Pix", "Dinheiro", "Cartão de débito", "Cartão de crédito", "Transferência", "Outro"], width=300)  # Cria a lista de formas de pagamento.
        forma.pack(anchor="w", padx=12)  # Posiciona a lista de formas de pagamento.

        def registrar():  # Define a função que registra o recebimento.
            p = mapa.get(escolha.get())  # Obtém a cobrança selecionada.
            if not p:  # Verifica se existe uma cobrança válida selecionada.
                messagebox.showerror("Pagamento", "Selecione uma cobrança em aberto.")  # Solicita a seleção de uma cobrança.
                return  # Interrompe a operação.
            try:  # Inicia o tratamento de erros de validação.
                PagamentoController().registrar_pagamento(p["id"], valor.get(), forma.get())  # Registra o valor recebido e a forma de pagamento.
                messagebox.showinfo("Pagamento", "Recebimento registrado com sucesso.")  # Confirma o registro do pagamento.
                self.pagamento_parcial()  # Atualiza a tela e os saldos.
            except ValueError as erro:  # Captura erros de validação.
                messagebox.showerror("Pagamento", str(erro))  # Exibe a mensagem do erro.

        botao(self.area, "Registrar recebimento", registrar).pack(anchor="w", padx=12, pady=18)  # Cria o botão de registro do recebimento.

    def presenca_rapida(self):  # Define a tela para registrar presença e falta.
        self.limpar_area()  # Limpa a tela atual.
        titulo(self.area, "Registro de presença").pack(fill="x", pady=10)  # Exibe o título da tela.
        alunos = Persistencia.listar("alunos")  # Obtém os alunos cadastrados.
        mapa = {f"{a['id']} - {a.get('nome','')}": a for a in alunos}  # Relaciona as opções aos registros dos alunos.
        aluno = ctk.CTkComboBox(self.area, values=list(mapa) or ["Cadastre alunos primeiro"], width=500)  # Cria a lista de alunos.
        aluno.pack(anchor="w", padx=12, pady=6)  # Posiciona a lista de alunos.
        modalidade = ctk.CTkComboBox(self.area, values=[m.get("nome", "") for m in Persistencia.listar("modalidades")] or ["Jiu-Jitsu", "Muay Thai", "Boxe"], width=300)  # Cria a lista de modalidades cadastradas ou opções padrão.
        modalidade.pack(anchor="w", padx=12, pady=6)  # Posiciona a lista de modalidades.
        data_aula = ctk.CTkEntry(self.area, width=300, placeholder_text=f"Data AAAA-MM-DD (padrão {date.today().isoformat()})")  # Cria o campo da data da aula.
        data_aula.pack(anchor="w", padx=12, pady=6)  # Posiciona o campo da data.
        horario = ctk.CTkEntry(self.area, width=300, placeholder_text="Horário, ex.: 19:00")  # Cria o campo do horário.
        horario.pack(anchor="w", padx=12, pady=6)  # Posiciona o campo do horário.
        turma = ctk.CTkEntry(self.area, width=300, placeholder_text="Turma (opcional)")  # Cria o campo opcional da turma.
        turma.pack(anchor="w", padx=12, pady=6)  # Posiciona o campo da turma.
        presente = ctk.CTkComboBox(self.area, values=["Presente", "Falta"], width=300)  # Cria a lista de presença ou falta.
        presente.pack(anchor="w", padx=12, pady=6)  # Posiciona a lista de presença.

        def registrar():  # Define a função que grava a frequência.
            a = mapa.get(aluno.get())  # Obtém o aluno selecionado.
            if not a:  # Verifica se o aluno selecionado existe.
                messagebox.showerror("Frequência", "Selecione um aluno cadastrado.")  # Informa que é necessário selecionar um aluno válido.
                return  # Interrompe a operação.
            try:  # Inicia o tratamento de erros.
                FrequenciaController().registrar(a["id"], modalidade.get(), data_aula.get().strip() or date.today().isoformat(),  # Envia o ID do aluno, a modalidade e a data informada ou a data atual.
                    horario.get().strip(), presente.get() == "Presente", turma.get().strip())  # Envia o horário, o indicador booleano de presença e a turma.
                messagebox.showinfo("Frequência", "Presença/falta registrada.")  # Confirma o registro.
            except ValueError as erro:  # Captura erros de validação.
                messagebox.showerror("Frequência", str(erro))  # Exibe a mensagem do erro.

        botao(self.area, "Registrar frequência", registrar).pack(anchor="w", padx=12, pady=14)  # Cria o botão de registro de frequência.

    def financeiro(self):  # Define a tela do fluxo de caixa.
        exigir_permissao("financeiro", "financeiro")
        self.limpar_area()  # Limpa a tela atual.
        titulo(self.area, "Fluxo de caixa").pack(fill="x", pady=10)  # Exibe o título financeiro.
        hoje = date.today()  # Obtém a data atual.
        inicio_mes = hoje.replace(day=1).isoformat()  # Calcula o primeiro dia do mês atual e converte para texto.
        fim = hoje.isoformat()  # Converte a data atual para texto.
        resumo = FinanceiroController().resumo(inicio_mes, fim)  # Obtém os indicadores financeiros do período.
        for rotulo, chave in [("Recebimentos no período", "recebimentos"), ("Despesas pagas no período", "despesas"),  # Define os indicadores de recebimentos e despesas.
                              ("Saldo do período", "saldo"), ("Saldo em aberto", "pendente")]:  # Define os indicadores de saldo e cobranças pendentes.
            ctk.CTkLabel(self.area, text=f"{rotulo}: {moeda(resumo[chave])}",  # Cria o texto com o rótulo e o valor formatado.
                         font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=12, pady=8)  # Define o tamanho da fonte, o alinhamento e o espaçamento.
        ctk.CTkLabel(self.area, text=f"Período: {inicio_mes} até {fim}",  # Exibe o intervalo considerado.
                     text_color=COLORS["muted"]).pack(anchor="w", padx=12, pady=8)  # Define a cor e o espaçamento do intervalo.
        botao(self.area, "Fechar caixa de hoje", self.fechamento_caixa).pack(anchor="w", padx=12, pady=10)  # Cria o botão de fechamento de caixa.

    def fechamento_caixa(self):  # Define o método de fechamento diário do caixa.
        exigir_permissao("financeiro", "financeiro")
        from controllers.financeiro_controller import FinanceiroController  # Importa o controlador financeiro dentro do método.
        hoje = date.today().isoformat()  # Obtém a data atual no formato AAAA-MM-DD.
        resultado = FinanceiroController().fechar_caixa(hoje, 0)  # Solicita o fechamento do caixa com saldo inicial zero.
        messagebox.showinfo("Fechamento de caixa",  # Abre uma janela com o resultado do fechamento.
            f"Data: {resultado['data']}\nSaldo inicial: {moeda(resultado['saldo_inicial'])}\nEntradas: {moeda(resultado['entradas'])}\nSaídas: {moeda(resultado['saidas'])}\nSaldo final: {moeda(resultado['saldo_final'])}")  # Exibe os valores do fechamento formatados como moeda.

    def relatorios(self):  # Define a tela de exportação de relatórios.
        exigir_permissao("relatorios", "relatorios")
        self.limpar_area()
        titulo(self.area, "Relatórios gerenciais").pack(fill="x", pady=10)
        ctk.CTkLabel(self.area, text="Exporte os relatórios operacionais e financeiros para PDF ou Excel.").pack(anchor="w", padx=12, pady=8)
        opcoes = {
            "Alunos": ("alunos", ["nome", "cpf", "telefone", "email", "status"]),
            "Matrículas": ("matriculas", ["aluno_nome", "plano_nome", "data_inicio", "data_fim", "status"]),
            "Pagamentos": ("pagamentos", ["aluno_nome", "descricao", "valor", "valor_pago", "vencimento", "data_pagamento", "status"]),
            "Despesas": ("despesas", ["descricao", "categoria", "valor", "valor_pago", "vencimento", "data_pagamento", "status"]),
            "Frequência": ("frequencias", ["aluno_nome", "modalidade", "data", "horario", "turma", "presenca"]),
            "Fechamentos": ("fechamentos_caixa", ["data", "saldo_inicial", "entradas", "saidas", "saldo_final"]),
        }
        opcoes_especiais = ["Inadimplência", "Vencimentos próximos (7 dias)", "Frequência por modalidade"]
        selecao = ctk.CTkComboBox(self.area, values=list(opcoes) + opcoes_especiais, width=360)
        selecao.pack(anchor="w", padx=12, pady=8)
        selecao.set("Inadimplência")

        def preparar_dados(nome):
            if nome in opcoes:
                arquivo, campos = opcoes[nome]
                registros = Persistencia.listar(arquivo)
                return campos, registros
            relatorios = RelatorioController()
            if nome == "Inadimplência":
                registros = relatorios.inadimplencia()
                return ["aluno_nome", "descricao", "vencimento", "valor", "valor_pago", "saldo", "dias_atraso"], registros
            if nome == "Vencimentos próximos (7 dias)":
                registros = relatorios.vencimentos_proximos(7)
                return ["aluno_nome", "descricao", "vencimento", "valor", "valor_pago", "saldo", "status"], registros
            registros = relatorios.frequencia_por_modalidade()
            return ["modalidade", "aulas_registradas", "presencas", "faltas", "percentual_presenca"], registros

        def exportar(tipo):
            nome = selecao.get()
            campos, registros = preparar_dados(nome)
            extensao = ".xlsx" if tipo == "Excel" else ".pdf"
            caminho = filedialog.asksaveasfilename(defaultextension=extensao,
                filetypes=[("Excel", "*.xlsx")] if tipo == "Excel" else [("PDF", "*.pdf")],
                initialfile=f"relatorio_{nome.lower().replace(' ', '_').replace('(', '').replace(')', '')}")
            if not caminho:
                return
            linhas = [[r.get(c, "") for c in campos] for r in registros]
            cabecalhos = [c.replace("_", " ").title() for c in campos]
            if tipo == "Excel":
                exportar_excel(caminho, nome, cabecalhos, linhas)
            else:
                exportar_pdf(caminho, f"Relatório — {nome}", cabecalhos, linhas)
            messagebox.showinfo("Relatório", f"Arquivo gerado:\n{caminho}")

        botao(self.area, "Exportar PDF", lambda: exportar("PDF")).pack(anchor="w", padx=12, pady=5)
        botao(self.area, "Exportar Excel", lambda: exportar("Excel")).pack(anchor="w", padx=12, pady=5)

    def ficha_aluno(self):
        """Exibe em uma única tela o cadastro, matrículas, pagamentos e frequência."""
        exigir_permissao("alunos", "listar")
        self.limpar_area()
        titulo(self.area, "Ficha completa do aluno").pack(fill="x", pady=10)
        alunos = Persistencia.listar("alunos")
        mapa = {f"{a.get('id')} - {a.get('nome', 'Aluno')}": a for a in alunos}
        ctk.CTkLabel(self.area, text="Selecione um aluno para consultar seu histórico completo.").pack(anchor="w", padx=12, pady=5)
        combo = ctk.CTkComboBox(self.area, values=list(mapa), width=520)
        combo.pack(anchor="w", padx=12, pady=5)
        saida = ctk.CTkTextbox(self.area, height=510)
        saida.pack(fill="both", expand=True, padx=12, pady=10)

        def carregar():
            aluno = mapa.get(combo.get())
            if not aluno:
                messagebox.showinfo("Ficha do aluno", "Selecione um aluno cadastrado.")
                return
            ficha = AlunoController().ficha_completa(aluno["id"])
            a = ficha["aluno"]
            atual = ficha["matricula_atual"]
            linhas = [f"FICHA DO ALUNO — {a.get('nome', '')}", "=" * 58,
                f"ID: {a.get('id', '')}", f"CPF: {a.get('cpf', '')}", f"Telefone: {a.get('telefone', '')}",
                f"E-mail: {a.get('email', '')}", f"Nascimento: {a.get('data_nascimento', '')}",
                f"Contato de emergência: {a.get('contato_emergencia', '')}", f"Status: {a.get('status', '')}", "",
                "MATRÍCULA ATUAL", "-" * 58]
            if atual:
                linhas += [f"Plano: {atual.get('plano_nome', '')}", f"Modalidade: {atual.get('modalidade', '')}",
                    f"Início: {atual.get('data_inicio', '')} | Término: {atual.get('data_fim', '')}", f"Status: {atual.get('status', '')}"]
            else:
                linhas.append("Nenhuma matrícula ativa encontrada.")
            linhas += ["", "HISTÓRICO DE MATRÍCULAS", "-" * 58]
            for m in ficha["matriculas"]:
                linhas.append(f"#{m.get('id')} | {m.get('plano_nome', '')} | {m.get('data_inicio', '')} a {m.get('data_fim', '')} | {m.get('status', '')}")
            linhas += ["", "HISTÓRICO DE PAGAMENTOS", "-" * 58]
            for p in ficha["pagamentos"]:
                linhas.append(f"#{p.get('id')} | {p.get('descricao', '')} | vence {p.get('vencimento', '')} | R$ {p.get('valor', 0)} | pago R$ {p.get('valor_pago', 0)} | {p.get('status', '')}")
            linhas += ["", "FREQUÊNCIA", "-" * 58]
            for f in ficha["frequencias"]:
                linhas.append(f"{f.get('data', '')} | {f.get('modalidade', '')} | {f.get('horario', '')} | {f.get('turma', '')} | {f.get('presenca', '')}")
            saida.configure(state="normal")
            saida.delete("1.0", "end")
            saida.insert("1.0", "\n".join(linhas))
            saida.configure(state="disabled")

        botao(self.area, "Consultar ficha", carregar).pack(anchor="w", padx=12, pady=(0, 12))

    def usuarios(self):  # Define a tela de criação e listagem de usuários.
        exigir_permissao("usuarios", "usuarios")
        self.limpar_area()  # Limpa a tela atual.
        titulo(self.area, "Usuários e permissões").pack(fill="x", pady=10)  # Exibe o título da tela.
        ctk.CTkLabel(self.area, text="Crie contas para administrador, recepção e professor. Senhas são armazenadas com hash PBKDF2.",  # Informa os perfis disponíveis e a utilização de hash para as senhas.
                     wraplength=750, text_color=COLORS["muted"]).pack(anchor="w", padx=12, pady=8)  # Define a largura máxima, a cor e o espaçamento do texto.
        nome = ctk.CTkEntry(self.area, width=400, placeholder_text="Nome completo")  # Cria o campo de nome completo.
        nome.pack(anchor="w", padx=12, pady=5)  # Posiciona o campo de nome.
        usuario = ctk.CTkEntry(self.area, width=400, placeholder_text="Nome de usuário")  # Cria o campo de nome de usuário.
        usuario.pack(anchor="w", padx=12, pady=5)  # Posiciona o campo de usuário.
        senha = ctk.CTkEntry(self.area, width=400, placeholder_text="Senha inicial", show="*")  # Cria o campo de senha com os caracteres ocultos.
        senha.pack(anchor="w", padx=12, pady=5)  # Posiciona o campo de senha.
        perfil = ctk.CTkComboBox(self.area, values=["Administrador", "Recepção", "Professor"], width=400)  # Cria a lista dos perfis permitidos.
        perfil.pack(anchor="w", padx=12, pady=5)  # Posiciona a lista de perfis.
        lista = ctk.CTkTextbox(self.area, height=230, width=700)  # Cria a área de texto que exibirá os usuários.
        lista.pack(anchor="w", padx=12, pady=12)  # Posiciona a lista de usuários.

        def atualizar_lista():  # Define a função que atualiza a lista de contas.
            lista.configure(state="normal")  # Permite alterações temporárias na caixa de texto.
            lista.delete("1.0", "end")  # Apaga o conteúdo anterior.
            for u in UsuarioController().listar():  # Consulta os usuários pelo controlador autorizado.
                lista.insert("end", f"#{u.get('id')} | {u.get('nome')} | {u.get('usuario')} | {u.get('perfil')} | {'Ativo' if u.get('ativo', True) else 'Inativo'}\n")  # Adiciona o ID, o nome, o usuário, o perfil e a situação.
            lista.configure(state="disabled")  # Impede que a listagem seja editada manualmente.

        def criar():  # Define a função de criação de usuários.
            try:
                UsuarioController().criar(nome.get(), usuario.get(), senha.get(), perfil.get())
            except (ValueError, PermissionError) as erro:
                messagebox.showerror("Usuário", str(erro))
                return
            senha.delete(0, "end")  # Limpa a senha após o cadastro.
            atualizar_lista()  # Atualiza a listagem de usuários.
            messagebox.showinfo("Usuário", "Usuário criado.")  # Confirma o cadastro.

        botao(self.area, "Criar usuário", criar).pack(anchor="w", padx=12, pady=4)  # Cria o botão para cadastrar o usuário.
        atualizar_lista()  # Exibe os usuários existentes quando a tela é aberta.

    def backup(self):  # Define o método para criar uma cópia de segurança.
        exigir_permissao("backup", "backup")
        try:  # Inicia o tratamento de erros do backup.
            destino = criar_backup()  # Executa o backup e obtém o caminho do arquivo criado.
            messagebox.showinfo("Backup", f"Backup criado em:\n{destino}")  # Exibe o caminho do backup.
        except OSError as erro:  # Captura erros relacionados ao sistema de arquivos.
            messagebox.showerror("Backup", str(erro))  # Exibe a mensagem do erro.

    def sair(self):  # Define o método de saída do sistema.
        definir_usuario(None)  # Limpa a sessão autenticada.
        self.tela_login.destroy()  # Fecha a janela de login e encerra a janela principal da aplicação.
