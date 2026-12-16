# Importa o CustomTkinter, biblioteca utilizada para criar interfaces gráficas modernas.
import customtkinter as ctk

# Importa o messagebox do Tkinter, utilizado para exibir mensagens de erro e avisos.
from tkinter import messagebox

# Importa o nome da aplicação e as cores definidas na configuração do sistema.
from config import APP_NAME, COLORS

# Importa o controlador responsável por verificar as credenciais do usuário.
from controllers.login_controller import LoginController

# Importa a função responsável por configurar o tema visual da interface.
from utils.tema import configurar_tema

# Importa a função que realiza o backup automático do sistema.
from utils.backup import backup_automatico

# Importa a tela administrativa que será aberta após o login bem-sucedido.
from views.tela_admin import TelaAdmin


# Cria a classe TelaLogin, que representa a janela principal de login.
# O ctk.CTk é a classe-base de uma janela do CustomTkinter.
class TelaLogin(ctk.CTk):

    # Define o método construtor, executado automaticamente ao criar a tela.
    def __init__(self):

        # Inicializa a janela principal herdada da classe ctk.CTk.
        super().__init__()

        # Aplica as configurações visuais do tema à interface.
        configurar_tema(ctk)

        # Define o título exibido na barra superior da janela.
        self.title(APP_NAME + " | Acesso")

        # Define o tamanho inicial da janela: 440 pixels de largura e 520 de altura.
        self.geometry("440x520")

        # Impede que o usuário altere a largura ou a altura da janela.
        self.resizable(False, False)

        # Define a cor de fundo da janela usando a configuração do sistema.
        self.configure(fg_color=COLORS["background"])

        # Cria um painel interno para organizar os elementos da tela de login.
        painel = ctk.CTkFrame(
            self,  # Define a janela principal como elemento que receberá o painel.
            fg_color=COLORS["panel"],  # Define a cor de fundo do painel.
            corner_radius=18  # Define o arredondamento dos cantos do painel.
        )

        # Posiciona o painel, preenchendo a janela e permitindo sua expansão.
        # padx e pady definem o espaçamento horizontal e vertical ao redor do painel.
        painel.pack(fill="both", expand=True, padx=28, pady=28)

        # Cria o título principal da tela com o nome CT FIGHT.
        ctk.CTkLabel(
            painel,  # Define o painel como local onde o texto será exibido.
            text="CT FIGHT",  # Define o texto mostrado na tela.
            font=ctk.CTkFont(size=32, weight="bold"),  # Define fonte grande e em negrito.
            text_color=COLORS["primary"]  # Define a cor do texto conforme o tema.
        ).pack(pady=(38, 4))  # Posiciona o título com espaçamento superior e inferior.

        # Cria um subtítulo que descreve a finalidade do sistema.
        ctk.CTkLabel(
            painel,  # Define o painel como local onde o subtítulo será exibido.
            text="GESTÃO DE ARTES MARCIAIS",  # Define o texto do subtítulo.
            text_color=COLORS["muted"]  # Define a cor secundária do texto.
        ).pack(pady=(0, 28))  # Posiciona o subtítulo com espaço abaixo.

        # Cria o campo em que o usuário informará seu nome de usuário.
        self.usuario = ctk.CTkEntry(
            painel,  # Define o painel como local do campo.
            placeholder_text="Usuário",  # Exibe uma orientação dentro do campo vazio.
            width=300,  # Define a largura do campo em pixels.
            height=42  # Define a altura do campo em pixels.
        )

        # Posiciona o campo de usuário com espaçamento vertical.
        self.usuario.pack(pady=8)

        # Cria o campo em que o usuário informará sua senha.
        self.senha = ctk.CTkEntry(
            painel,  # Define o painel como local do campo.
            placeholder_text="Senha",  # Exibe uma orientação dentro do campo vazio.
            show="*",  # Oculta os caracteres digitados, mostrando asteriscos.
            width=300,  # Define a largura do campo em pixels.
            height=42  # Define a altura do campo em pixels.
        )

        # Posiciona o campo de senha com espaçamento vertical.
        self.senha.pack(pady=8)

        # Cria o botão responsável por iniciar o processo de autenticação.
        ctk.CTkButton(
            painel,  # Define o painel como local do botão.
            text="Entrar",  # Define o texto exibido no botão.
            width=300,  # Define a largura do botão em pixels.
            height=42,  # Define a altura do botão em pixels.
            command=self.entrar,  # Executa o método entrar quando o botão é clicado.
            fg_color=COLORS["primary"],  # Define a cor de fundo do botão.
            text_color="#101820"  # Define a cor do texto do botão.
        ).pack(pady=20)  # Posiciona o botão com espaçamento vertical.

        # Cria um texto informativo com as credenciais iniciais de acesso.
        ctk.CTkLabel(
            painel,  # Define o painel como local do texto.
            text="Primeiro acesso: admin / admin123",  # Informa usuário e senha iniciais.
            text_color=COLORS["muted"]  # Define a cor secundária do texto.
        ).pack(pady=8)  # Posiciona o texto com espaçamento vertical.

        # Associa a tecla Enter ao método entrar.
        # Assim, o usuário pode tentar acessar o sistema sem clicar no botão.
        self.bind("<Return>", lambda _event: self.entrar())

    # Define o método responsável por realizar o login no sistema.
    def entrar(self):

        # Obtém o texto digitado no campo de usuário.
        # strip() remove espaços em branco do início e do final do nome.
        # Em seguida, obtém a senha digitada no campo de senha.
        # O LoginController verifica se as credenciais são válidas.
        usuario = LoginController().autenticar(
            self.usuario.get().strip(),  # Recupera o nome de usuário sem espaços nas extremidades.
            self.senha.get()  # Recupera a senha digitada.
        )

        # Verifica se a autenticação não retornou um usuário válido.
        if not usuario:

            # Exibe uma mensagem de erro informando que o acesso foi negado.
            messagebox.showerror(
                "Acesso negado",  # Define o título da janela de erro.
                "Usuário ou senha inválidos."  # Define a mensagem apresentada ao usuário.
            )

            # Encerra o método para impedir que o login continue.
            return

        # O backup é executado depois da autenticação.
        # Erros de backup do tipo OSError não impedem o acesso ao sistema.

        # Inicia um bloco para tentar executar o backup automático.
        try:

            # Executa a função responsável pelo backup automático.
            backup_automatico()

        # Captura erros de entrada e saída relacionados ao backup.
        except OSError:

            # Ignora esse tipo de erro para permitir que o login continue.
            pass

        # Oculta a janela de login sem destruí-la.
        # Isso permite manter a janela disponível caso seja necessário retornar a ela.
        self.withdraw()

        # Cria e abre a tela administrativa.
        # self é a janela de login, passada como referência à tela administrativa.
        # usuario contém os dados retornados pelo controlador após a autenticação.
        TelaAdmin(self, usuario)