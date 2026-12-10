from decimal import Decimal, InvalidOperation

def numero(valor):
    try:
        return float(Decimal(str(valor or "0").replace(",", ".")))
    except (InvalidOperation, ValueError):
        return 0.0
    

def moeda(valor):
    numero_formado=f"{numero(valor):,.2f}"
    # Resultado será R$ 1.000,00
    return "R$ " + numero_formado.replace(",", "X").replace(".", ",").replace("X", ".")

def hoje():
    from datetime import date
    return date.today().strftime("%d/%m/%Y")