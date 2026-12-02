from config import REGRAS_PAGAMENTO
class Pagamento:
    def __init__(self, forma_selecionada: str):
        if forma_selecionada not in REGRAS_PAGAMENTO:
            raise ValueError(f"Forma de pagamento '{forma_selecionada}' inválida.")
        self.forma_selecionada=forma_selecionada
    def calcular_valor_final(self,valor_base: float) -> float:
        """Calcular o valor total que o elemento que o cliente deve pagar após aplicar o desconto ou juros da forma escolhida"""
        fator= REGRAS_PAGAMENTO[self.forma_selecionada]["fator"]
        """Multiplica o valor bruto pelo fator de ajuste e retorna o resultado final"""
        return valor_base*(1.0+fator)
    
    def obter_detalhes_ajustes(self, valor_base: float) -> float:
        """Retorna o valor absoluto em reais do desconto (retorno negativo) ou acréscimo (retorno positivo) aplicado"""
        fator= REGRAS_PAGAMENTO[self.forma_selecionada]["fator"]
        return valor_base*fator
    
    def obter_descricao_regra(self) -> str:
        return REGRAS_PAGAMENTO[self.forma_selecionada]["descricao"]