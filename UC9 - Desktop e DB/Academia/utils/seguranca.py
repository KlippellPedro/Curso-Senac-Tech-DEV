import hashlib
import hmac
import secrets

def gerar_hash(senha):
    """Gera um hash seguro para a senha fornecida usando SHA-256."""
    # Gera um salt aleatório
    salt = secrets.token_bytes(16)

    derivado=hashlib.pbkdf2_hmac('sha256', senha.encode("utf-8"), salt.encode("utf-8"), 240000)
    
    return f"pbkdf2_sha256${salt}${derivado.hex()}"

def verificar_senha(senha,valor_armazenado):
    if valor_armazenado and not valor_armazenado.startswith("pbkdf2_sha256$"):
        return hmac.compare_digest(senha, valor_armazenado)
    try:
        _, salt, hash_armazenado = valor_armazenado.split("$", 2)
        atual=hashlib.pbkdf2_hmac('sha256', senha.encode("utf-8"), salt.encode("utf-8"), 240000).hex()
        return hmac.compare_digest(atual, hash_armazenado)
    except(ValueError, TypeError):
        return False
    
    
