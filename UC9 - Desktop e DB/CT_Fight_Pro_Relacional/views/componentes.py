import customtkinter as ctk  # Importa a biblioteca CustomTkinter, utilizada para criar interfaces gráficas modernas em Python.

from config import COLORS  # Importa o dicionário COLORS do arquivo config.py, que contém as cores padronizadas do sistema CT Fight Pro.


def botao(master, texto, comando, cor=None):  # Define uma função chamada botao, que cria um botão personalizado e recebe o componente pai, o texto, a ação e uma cor opcional.
    return ctk.CTkButton(  # Cria e retorna um botão personalizado da biblioteca CustomTkinter.
        master,  # Define o componente pai no qual o botão será inserido, como uma janela, um frame ou um painel.
        text=texto,  # Define o texto que será exibido dentro do botão.
        command=comando,  # Define a função que será executada quando o usuário clicar no botão.
        fg_color=cor or COLORS["primary"],  # Define a cor de fundo do botão; utiliza a cor informada em cor ou, se ela não for informada ou for vazia, utiliza a cor primária do sistema.
        hover_color=COLORS["primary_hover"],  # Define a cor de fundo do botão quando o mouse passa sobre ele.
        text_color="#101820",  # Define a cor do texto do botão utilizando um tom escuro.
        corner_radius=8,  # Define o arredondamento dos cantos do botão em 8 pixels.
        height=36  # Define a altura do botão em 36 pixels.
    )  # Finaliza a criação do botão e retorna o componente para quem chamou a função.


def titulo(master, texto):  # Define uma função chamada titulo, que cria um componente de texto para ser utilizado como título em uma tela.
    return ctk.CTkLabel(  # Cria e retorna um rótulo personalizado da biblioteca CustomTkinter.
        master,  # Define o componente pai no qual o título será inserido.
        text=texto,  # Define o texto que será exibido como título.
        font=ctk.CTkFont(size=24, weight="bold"),  # Define a fonte do título com tamanho de 24 pixels e estilo negrito.
        text_color=COLORS["text"],  # Define a cor do texto utilizando a cor principal dos textos configurada no sistema.
        anchor="w"  # Alinha o texto à esquerda dentro da área disponível do componente.
    )  # Finaliza a criação do título e retorna o componente para quem chamou a função.