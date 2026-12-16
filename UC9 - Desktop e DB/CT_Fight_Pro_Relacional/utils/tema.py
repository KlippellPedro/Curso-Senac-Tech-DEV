# Define a função responsável por configurar o tema visual do sistema.
# O parâmetro ctk recebe o módulo CustomTkinter.
def configurar_tema(ctk):

    # Define o modo de aparência como escuro (dark).
    # Isso faz com que as janelas e os componentes utilizem o tema escuro.
    ctk.set_appearance_mode("dark")

    # Define o tema de cores padrão como azul-escuro (dark-blue).
    # Esse tema influencia as cores padrão de botões, campos e outros componentes.
    ctk.set_default_color_theme("dark-blue")