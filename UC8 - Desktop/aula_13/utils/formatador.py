from datetime import datetime
class Formatador:
    @staticmethod
    def moeda(valor):
        try:
            valor=float(valor)
            texto=f"R$ {valor:,.2f}"
            texto=texto.replace(",", "x")
            texto=texto.replace(".", ",")
            texto=texto.replace("x", ".")

            return texto
        except Exception:
            return "R$ 0,00"
    
    @staticmethod
    def percentual(valor):
        try:
            valor=float(valor)
            return f"{valor:.0f}%"
        except Exception:
            return "0%"
    
    @staticmethod
    def quantidade(valor):
        try:
            return str(int(valor))
        except Exception:
            return "0"
        
    @staticmethod
    def data(data):
        if isinstance(data, datetime):
            return data.strftime("%d/%m/%Y")
        return str(data)
    
    @staticmethod
    def hora(data):
        if isinstance(data,datetime):
            return data.strftime("%H:%M")
        return str(data)
    
    @staticmethod
    def data_hora(data):
        if isinstance(data, datetime):
            return data.strftime("%d/%m/%Y %H:%M")
        return str(data)
    
    @staticmethod
    def hoje():
        return datetime.now().strftime("%d/%m/%Y")
    
    @staticmethod
    def agora():
        return datetime.now().strftime("%H:%M:%S")