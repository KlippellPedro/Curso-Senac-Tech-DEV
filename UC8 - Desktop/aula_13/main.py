import customtkinter as ctk
from config import TEMA_CORES
from utils.persistencia import Persistencia
from controllers.login_controller import LoginController
from controllers.produto_controller import ProdutoController
from controllers.venda_controller import VendaController
from controllers.relatorio_controller import RelatorioController
from views.tela_login import TelaLogin
from views.tela_caixa import TelaCaixa
from views.tela_admin import TelaAdmin

class JanelaPrincipal(ctk.CTk):
    def __init__(self):
        super().__init__() # Executa a inicialização nativa da janela do CustomTkinter

        # Fase 1: Inicialização dos diretórios fisicos
        Persistencia.inicializar_diretorios() # Garante que os diretórios de dados, assents e backups existam

        # Fase 2: Configuração do ambiente da janela gráfica
        self.title("Sorveteria TabajaraCorp - Sistema de gestão da sorveteria") # Define o título da janela
        self.geometry("1100x680")
        self.minsize(1024, 640) # Define o tamanho mínimo da janela
        ctk.set_appearance_mode("light") # Define o modo de aparência (light/dark)

        # Fase 3: Instancialização da camada dos controladores compartilhados
        self.login_controller = LoginController() # Inicializa o gestor de logins, criando o usuário admin padrão se não existir
        self.produto_controller = ProdutoController() # Inicializa o gestor de produtos, carregando os produtos do arquivo JSON
        self.venda_controller = VendaController(self.produto_controller)
        self.relatorio_controller = RelatorioController(self.venda_controller)

        self.frame_atual = None # Guarda a referência do frame atual exibido na janela

        # Fase 4: Disparo na tela inicial (roteamento)
        self.chavear_tela("login") # Exibe a tela de login ao iniciar o sistema
    
    def chavear_tela(self,nome_tela:str):
        """Gerencia o ciclo de vida das telas, destruindo a visualização ativa anterior e instanciando o novo contexto"""
        if self.frame_atual is not None: # Verifica se já existe alguma tela desenhada e renderizada antes
            self.frame_atual.destroy() # Destrói o frame ativo liberando os componenetes da memória

        # Roteador 1: Renderização da tela de login
        if nome_tela=="login":
            """Instancia a TelaLogin passando a si mesmo como mestre"""
            self.frame_atual=TelaLogin(master=self, login_controller=self.login_controller, calback_sucesso=self._ao_logar_com_sucesso)
        
        # Roteador 2: Renderização da tela do caixa
        elif nome_tela=="caixa":
            # Instancia a TelaCaixa conectando os controladores de venda e produto ao master
            self.frame_atual=TelaCaixa(master=self, login_controller=self.login_controller, produto_controller=self.produto_controller, venda_controller=self.venda_controller, callback_menu=self.chavear_tela)
        
        # Roteador 3: Renderização da tela do adm
        elif nome_tela=="admin":
            self.frame_atual=TelaAdmin(master=self, login_controller=self.login_controller, produto_controller=self.produto_controller, venda_controller=self.venda_controller, relatorio_controller=self.relatorio_controller, callback_menu=self.chavear_tela) 
    
    def _ao_logar_com_sucesso(self, usuario_autenticado):
        """Se o usuário autenticado possuir cargo e nível de acesso administrador"""
        if usuario_autenticado.e_admin():
            self.chavear_tela("admin")
        else:
            self.chavear_tela("caixa")

if __name__=="__main__":
    app=JanelaPrincipal() # Cria a instância da janela principal
    app.mainloop() # Inicia o loop de eventos do CustomTkinter