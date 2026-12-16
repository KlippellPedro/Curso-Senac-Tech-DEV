# Define a função que verifica se um campo obrigatório foi preenchido.
# valor é o conteúdo informado pelo usuário.
# nome é o nome do campo que será utilizado na mensagem de erro.
def campo_obrigatorio(valor, nome):

    # Converte o valor para texto.
    # Se valor for None ou outro valor considerado falso, utiliza uma string vazia.
    # strip() remove os espaços em branco do início e do final do texto.
    # O if verifica se, após essa limpeza, o conteúdo está vazio.
    if not str(valor or "").strip():

        # Interrompe a execução e informa que o campo precisa ser preenchido.
        raise ValueError(f"O campo '{nome}' é obrigatório.")


# Define a função que verifica se um valor é numérico e não negativo.
# valor é o conteúdo que será validado.
# nome é opcional e, se não for informado, assume o texto "Valor".
def valor_positivo(valor, nome="Valor"):

    # Inicia um bloco para tentar converter o conteúdo em número.
    try:

        # Converte o valor para texto.
        # Substitui a vírgula decimal por ponto para aceitar valores como "10,50".
        # Depois, converte o texto para o tipo numérico float.
        numero = float(str(valor).replace(",", "."))

    # Captura erros caso a conversão não seja possível.
    # TypeError ocorre quando o tipo do valor não permite a conversão.
    # ValueError ocorre quando o texto não representa um número válido.
    except (TypeError, ValueError):

        # Interrompe a execução e informa que o campo precisa conter um número.
        raise ValueError(f"{nome} deve ser numérico.")

    # Verifica se o número informado é menor que zero.
    if numero < 0:

        # Interrompe a execução e informa que valores negativos não são permitidos.
        raise ValueError(f"{nome} não pode ser negativo.")

    # Retorna o número convertido para que possa ser utilizado pelo restante do sistema.
    return numero