def campo_obrigatorio(valor,nome):
    if not str(valor).strip():
        raise ValueError(f"O campo '{nome}' é obrigatório.")

def valor_positivo(valor,nome="Valor"):
    try:
        numero=float(str(valor).replace(",", "."))
    except (TypeError, ValueError):
        raise ValueError(f"O campo '{nome}' deve ser um número válido.")
    if numero <= 0:
        raise ValueError(f"O campo '{nome}' deve ser um valor positivo.")
    return numero