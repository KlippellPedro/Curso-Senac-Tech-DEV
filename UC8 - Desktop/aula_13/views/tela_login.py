import customtkinter as ctk
from tkinter import messagebox
from config import TEMA_CORES
from views.components import BotaoCustomizado

class TelaLogin(ctk.CTkFrame):
    def __init__(self, master, login_controller, calback_sucesso):
        """Método construtor que inicializa a interface grafica do formulario de login"""
        super().__init__(master=master,fg_color=TEMA_CORES["fundo_claro"])
        self.login_controller=login_controller
        self.callback_sucesso=calback_sucesso

        self.pack(fill="both", expand=True)
        self._construir_interface()
    
    def _construir_interface(self):
        """Método privado que cria, alinha e posiciona todos os widgets internos do formulario"""
        
        """Container central de autenticação.
        Cria um sub-frame centralizado simulando um card flutuante em brando para o formulario"""
        self.card_central=ctk.CTkFrame(self,fg_color=TEMA_CORES["card_claro"], corner_radius=15,border_width=1,border_color="#E0E0E0",width=400, height=450)
        self.card_central.pack(expand=True,pady=40)
        self.card_central.pack_propagate(False)

        self.lbl_logo=ctk.CTkLabel(self.card_central,text=" SORVETERIA ", font=ctk.CTkFont(family="Arial", size=24, weight="bold"), text_color=TEMA_CORES["secundaria"])
        self.lbl_logo.pack(pady=(35,25))
        # Campo de entrada: Usuario/Login
        self.lbl_usuario=ctk.CTkLabel(self.card_central,text="Usuário de acesso:", font=ctk.CTkFont(family="Arial", size=12, weight="bold"), text_color=TEMA_CORES["texto_claro"])
        self.lbl_usuario.pack(anchor="w", padx=40, pady=(5,0))

        """Widget de entrada do texto configurado com os cantos arredondados e cor de borda"""
        self.txt_usuario=ctk.CTkEntry(self.card_central, placeholder_text="Digite seu login (ex: admin)", width=320, height=35, corner_radius=8,border_color="#CCCCCC")
        self.txt_usuario.pack(padx=40,pady=(2,15))
        """Campo de entrada: senha de acesso"""
        self.lbl_senha=ctk.CTkLabel(self.card_central,text="Senha de segurança: ", font=ctk.CTkFont(family="Arial", size=12, weight="bold"), text_color=TEMA_CORES["texto_claro"])
        self.lbl_senha.pack(anchor="w", padx=40, pady=(5,0))
        """Widget de entrada de texto configurado com o caractere ocultador show=*. Ocultando a senha digitada"""
        self.txt_senha=ctk.CTkEntry(self.card_central, placeholder_text="Digite sua senha...", show="*", width=320,height=35,corner_radius=8,border_color="#CCCCCC")
        self.txt_senha.pack(padx=40,pady=(2,30))
        """Vincula o evento da tecla Enter diretamente à execução do login para agilizar a operação"""
        self.txt_senha.bind("<Return>",lambda event: self._executar_login())

        """Botão de confirmação."""
        """Instancia o botão utilizando nosso componente reutilizarém configurando a chamada da ação do login"""
        self.btn_entrar=BotaoCustomizado(self.card_central, text="ENTRAR NO SISTEMA", comando=self._executar_login,cor_fundo=TEMA_CORES["primaria"],width=320)
        self.btn_entrar.pack(padx=40,pady=(0,20))
    
    def _executar_login(self):
        """Método privado que captura as strings digitadas, aciona o controlador e trata o resultado visual"""
        login_digitado=self.txt_usuario.get().strip()
        senha_digitada=self.txt_senha.get()

        """Aciona o método de autenticação do controlador, repassando os dados coletados na tela"""
        if self.login_controller.autenticar(login_digitado,senha_digitada):
            self.txt_usuario.delete(0,"end")
            self.txt_senha.delete(0,"end")

            self.callback_sucesso(self.login_controller.usuario_atual)
        else:
            messagebox.showerror("Acesso Negado", "Usuário ou senha inválidos. \n")
