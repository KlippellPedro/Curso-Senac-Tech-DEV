import uuid
from config import FILE_VENDAS
from utils.persistencia import Persistencia
from models.venda import Venda
from models.carrinho import Carrinho
from models.pagamento import Pagamento
from controllers.produto_controller import ProdutoController

class VendaController:
    def __init__(self, produto_controller:ProdutoController):
        self.produto_controller=produto_controller
        self.vendas={}
        self._carregar_vendas()
    
    def _carregar_vendas(self):
        """Métordo privado que lê os registros do arquivo JSON e popula o dicionário de vendas na memória"""
        dados_json=Persistencia.carregar(FILE_VENDAS, [])
        for dados in dados_json:
            venda= Venda.from_dict(dados)
            self.vendas[venda.id_venda]= venda
    
    def _salvar_vendas(self):
        lista_vendas_dict=[venda.to_dict() for venda in self.vendas.values()]
        Persistencia.salvar(FILE_VENDAS, lista_vendas_dict)

    def processar_fechamento_venda(self,carrinho: Carrinho,forma_pagamento:str, id_caixa:str,nome_caixa:str)->tuple:
        """Processa a finalização de uma venda aplicando as regras de pagamento e baixando o estoque"""
        if not carrinho.itens:
            return False, "Operação inválida. Não é possível fechar uma venda com o carrinho vazio."
        # Fase 1 - Dupla validação de segurança do estoque
        for item in carrinho.itens.values():
            prod_catalogo=self.produto_controller.produtos.get(item.produto.id_produto)
            if not prod_catalogo or not prod_catalogo.tem_estoque_disponivel(item.quantidade):
                return False, f"Estoque insuficiente para o sabor: {item.produto.nome} (Solicitado: {item.quantidade})."
            
        # Fase 2 - Cálculo financeiro através do model pagamento
        processador_pagamento=Pagamento(forma_pagamento)
        total_bruto=carrinho.total_base
        total_liquido=processador_pagamento.calcular_valor_final(total_bruto)

        # Fase 3 - Conversão de itens em formato simplificado para auditoria
        itens_simplificado=[]
        for item in carrinho.itens.values():
            itens_simplificado.append({
                "id_produto": item.produto.id_produto,
                "nome": item.produto.nome,
                "quantidade": item.quantidade,
                "preco_unitario": item.produto.preco_base,
                "subtotal": item.subtotal
            })
        
        # Fase 4 - Efetivação e baixa permanente no estoque
        for item in carrinho.itens.values():
            self.produto_controller.alterar_quantidade_estoque(item.produto.id_produto, -item.quantidade)
        
        # Fase 5 - Emissaõ do objeto venda e persistência
        id_venda_gerado=str(uuid.uuid4())[:8].upper()
        """Gera um código identificador único curto de 8 caracteres em caixa alta"""
        nova_venda= Venda(id_venda=id_venda_gerado,id_usuario_caixa=id_caixa, nome_caixa=nome_caixa,itens_simplificados=itens_simplificado,valor_bruto=total_bruto,valor_liquido=total_liquido,forma_pagamento=forma_pagamento)
        """Registra a nova venda no dicionário"""
        self.vendas[id_venda_gerado]=nova_venda
        self._salvar_vendas()

        # Fase 6 - Geração da string do comprovante fiscal
        comprovante=self.gerar_texto_comprovante(nova_venda)
        carrinho.limpar_carrinho()
        return True, comprovante
    
    def cancelar_venda(self, id_venda:str)->tuple:
        """Cancela uma venda realizada, restaurando as quantidades dos produtos de volta para o estoque fisico"""
        if id_venda not in self.vendas:
            return False, "Código de transação de venda não foi localizado no histórico do sistema"
        
        venda=self.vendas[id_venda]
        if not venda.cancelar_transacao():
            return False, "Esta venda já se encontra cancelada no banco de dados do sistema"
        
        # Restauração do inventário (devolução dos sorvetes)
        for item in venda.itens_simplificados:
            self.produto_controller.alterar_quantidade_estoque(item["id_produto"], item["quantidade"])
        self._salvar_vendas()
        return True, f"Venda {id_venda} cancelada com sucesso! Itens estornados e devolvidos ao estoque"

    def gerar_texto_comprovante(self,venda:Venda)-> str:
        """Gera uma string formatada simulando a impressão fisica de um cupom fiscal"""
        linhas=[
            "=====================================",
            "      Sorveteria TabajaraCorp",
            "=====================================",
            f"CUPOM FISCAL DE VENDA: {venda.id_venda}",
            f"DATA/HORA: {venda.data_hora}",
            f"OPERADOR: {venda.nome_caixa}",
            "-----------------------------------------",
            "ITEM       QTD      UNIT(R$)      SUB(R$)"
        ]
        for item in venda.itens_simplificados:
            nome_cortado=item["nome"][:12]
            linhas.append(f"{nome_cortado:<12} {item['quantidade']:<7} {item['preco_unitario']:<11.2f} {item['subtotal']:.2f}")
        
        linhas.extend([
            "=====================================",
            f"TOTAL BRUTO DOS PRODUTOS: R$ {venda.valor_bruto:.2f}",
            f"Forma de pagamento:             {venda.forma_pagamento}",
            f"VALOR LÍQUIDO PAGO           R$ {venda.valor_liquido:.2f}",
            "=====================================",
            "         OBRIGADO PELA PREFERÊNCIA!      ",
            "              VOLTE SEMPRE.              ",
        ])
        return "\n".join(linhas)
