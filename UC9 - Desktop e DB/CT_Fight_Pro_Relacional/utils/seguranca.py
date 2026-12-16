# Importa o módulo hashlib, utilizado para gerar hashes criptográficos e derivar chaves a partir de senhas.
import hashlib

# Importa o módulo hmac, que oferece comparação segura de valores sensíveis.
import hmac

# Importa o módulo secrets, utilizado para gerar valores aleatórios adequados para fins de segurança.
import secrets


# Define a função responsável por gerar o hash de uma senha.
# O parâmetro senha recebe a senha original digitada pelo usuário.
def gerar_hash(senha):

    # Utiliza o algoritmo PBKDF2 para armazenar uma representação derivada da senha,
    # em vez de guardar a senha original em texto simples.

    # Gera um salt aleatório de 16 bytes, representado por 32 caracteres hexadecimais.
    # O salt é um valor aleatório adicionado ao processo de derivação da senha.
    salt = secrets.token_hex(16)

    # Deriva um hash da senha utilizando o algoritmo PBKDF2 com HMAC-SHA256.
    # "sha256" define o algoritmo de hash utilizado.
    # senha.encode("utf-8") converte a senha de texto para bytes.
    # salt.encode("utf-8") converte o salt para bytes.
    # 240000 define a quantidade de iterações do algoritmo.
    derivada = hashlib.pbkdf2_hmac(
        "sha256",  # Define o algoritmo criptográfico SHA-256.
        senha.encode("utf-8"),  # Converte a senha para bytes.
        salt.encode("utf-8"),  # Converte o salt para bytes.
        240000  # Define 240.000 iterações para aumentar o custo de cada tentativa.
    )

    # Retorna uma string contendo o identificador do algoritmo, o salt e o hash derivado.
    # O método hex() transforma os bytes do hash em uma representação hexadecimal.
    # O símbolo $ separa as três partes armazenadas.
    return f"pbkdf2_sha256${salt}${derivada.hex()}"


# Define a função responsável por verificar se uma senha corresponde ao valor armazenado.
# senha é a senha digitada pelo usuário.
# valor_armazenado é a senha antiga ou o hash salvo no sistema.
def verificar_senha(senha, valor_armazenado):

    # Verifica se existe um valor armazenado e se ele não utiliza o formato atual de hash.
    # Essa condição permite compatibilidade com contas antigas do protótipo
    # que ainda possuem senhas armazenadas em texto simples.
    if valor_armazenado and not valor_armazenado.startswith("pbkdf2_sha256$"):

        # Compara a senha digitada com o valor antigo armazenado.
        # compare_digest() realiza a comparação de maneira mais segura contra ataques
        # que tentam inferir informações a partir do tempo de comparação.
        return hmac.compare_digest(senha, valor_armazenado)

    # Inicia um bloco para tentar interpretar o hash armazenado e verificar a senha.
    try:

        # Divide o valor armazenado em três partes separadas pelo caractere $.
        # O primeiro elemento identifica o algoritmo.
        # salt contém o valor aleatório utilizado na geração do hash.
        # hash_esperado contém o hash que foi armazenado anteriormente.
        # O limite 2 permite dividir a string em, no máximo, três partes.
        _, salt, hash_esperado = valor_armazenado.split("$", 2)

        # Gera novamente o hash da senha digitada usando o mesmo algoritmo,
        # o mesmo salt e a mesma quantidade de iterações.
        # Como o salt é o mesmo, a senha correta deve produzir o mesmo resultado.
        # hex() converte o resultado para uma string hexadecimal.
        atual = hashlib.pbkdf2_hmac(
            "sha256",  # Utiliza o algoritmo SHA-256.
            senha.encode("utf-8"),  # Converte a senha digitada para bytes.
            salt.encode("utf-8"),  # Utiliza o salt armazenado.
            240000  # Utiliza a mesma quantidade de iterações da geração original.
        ).hex()

        # Compara o hash recém-calculado com o hash armazenado.
        # Retorna True se forem iguais ou False se forem diferentes.
        return hmac.compare_digest(atual, hash_esperado)

    # Captura erros caso o valor armazenado não tenha o formato esperado
    # ou caso seja um valor incompatível, como None.
    except (ValueError, AttributeError):

        # Retorna False quando não é possível verificar a senha corretamente.
        return False