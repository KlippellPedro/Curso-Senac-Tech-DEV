# Importa Decimal para realizar conversões numéricas com maior precisão decimal.
from decimal import Decimal, InvalidOperation

# Define a função numero, que recebe um valor e tenta convertê-lo em número decimal.
def numero(valor):

    # Inicia um bloco de tratamento de erros para evitar que valores inválidos interrompam o programa.
    try:

        # Converte o valor para texto e substitui valores vazios ou None por "0".
        # Em seguida, troca a vírgula decimal por ponto para aceitar formatos como "15,50".
        # Decimal converte o texto para um número decimal.
        # float transforma o resultado em um número do tipo float.
        return float(Decimal(str(valor or "0").replace(",", ".")))

    # Captura erros de conversão decimal ou de valor inválido.
    except (InvalidOperation, ValueError):

        # Retorna 0.0 quando não é possível converter o valor informado.
        return 0.0


# Define a função moeda, que recebe um valor e o formata como moeda brasileira.
def moeda(valor):

    # Converte o valor usando a função numero e formata com duas casas decimais.
    # O formato :, utiliza separador de milhares e ponto como separador decimal.
    # Por exemplo, 1234.5 será formatado como "1,234.50".
    numero_formatado = f"{numero(valor):,.2f}"

    # Monta a representação em reais.
    # Primeiro, substitui a vírgula dos milhares por "X" temporariamente.
    # Depois, troca o ponto decimal por vírgula.
    # Por fim, substitui "X" por ponto para representar os milhares no padrão brasileiro.
    # O resultado será, por exemplo, "R$ 1.234,50".
    return "R$ " + numero_formatado.replace(",", "X").replace(".", ",").replace("X", ".")


# Define a função hoje, que retorna a data atual no formato ISO.
def hoje():

    # Importa date dentro da função, pois ela será utilizada apenas aqui.
    from datetime import date

    # Obtém a data atual e converte para texto no formato AAAA-MM-DD.
    # Por exemplo, 14 de outubro de 2026 será retornado como "2026-10-14".
    return date.today().isoformat()