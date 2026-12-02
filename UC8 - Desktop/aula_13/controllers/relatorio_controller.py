import csv # Importa o módulo para gerar e exportar relatórios em planilhas
import os
import datetime
from config import BACKUP_DIR
from controllers.venda_controller import VendaController

class RelatorioController:
    def __init__(self, venda_controller:VendaController):
        self.venda_controller=venda_controller
    
    def obter_dados_dashboard(self)-> dict:
        """Processa e copila todos os indicadores do faturamento e vendas exigidos pelo painel administrativo. Retorna um dicionario estruturado com faturamento do dia, faturamento do mês, ranking e avisos de estoque"""
        hoje_str=datetime.datetime.now().strftime("%Y-%m-%d")
        mes_atual_str=datetime.datetime.now().strftime("%Y-%m")

        faturamento_dia=0.0
        faturamento_mes=0.0
        contagem_vendas_dia=0
        contagem_vendas_mes=0
        ranking_sabores={}

        for venda in self.venda_controller.vendas.values():
            if venda.status== "Cancelada":
                continue
            if venda.data_hora.startswith(hoje_str):
                faturamento_dia+=venda.valor_liquido
                contagem_vendas_dia+=1
            if venda.data_hora.startswith(mes_atual_str):
                faturamento_mes+=venda.valor_liquido
                contagem_vendas_mes+=1
            
            for item in venda.itens_simplificados:
                nome_sabor=item["nome"]
                ranking_sabores[nome_sabor]= ranking_sabores.get(nome_sabor, 0)+ item["quantidade"]
        
        sabor_mais_vendido="Nenhum"
        if ranking_sabores:
            sabor_mais_vendido=max(ranking_sabores,key=ranking_sabores.get)
        lista_baixo_estoque=self.venda_controller.produto_controller.obter_produtos_estoque_baixo()
        return{
            "faturamento_dia":faturamento_dia,
            "faturamento_mes":faturamento_mes,
            "vendas_dia":contagem_vendas_dia,
            "vendas_mes": contagem_vendas_mes,
            "sabor_mais_vendido":sabor_mais_vendido,
            "ranking_sabores": ranking_sabores,
            "total_baixo_estoque": len(lista_baixo_estoque)
        }
    
    def exportar_vendas_csv(self)->tuple:
        """Gera e exporta uma planilha estruturada em formato CSV com todo o histórico de tansações de caixa para auditorias"""
        try:
            nome_arquivo=f"relatorio_vendas_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            caminho_completo=os.path.join(BACKUP_DIR, nome_arquivo)

            with open(caminho_completo, 'w', newline='', encoding='utf-8') as arquivo_csv:
                escritor=csv.writer(arquivo_csv, delimiter=";")
                escritor.writerow(["ID_VENDA", "DATA_HORA", "OPERADOR_CAIXA", "VALOR_BRUTO(R$)", "VALOR_LIQUIDO", "FORMA_PAGAMENTO", "STATUS"])

                for venda in sorted(self.venda_controller.vendas.values(), key=lambda v: v.data_hora, reverse=True):
                    escritor.writerow([venda.id_venda,venda.data_hora,venda.nome_caixa, f"{venda.valor_bruto:.2f}", f"{venda.valor_liquido:.2f}",venda.forma_pagamento,venda.status])
            return True, caminho_completo
        except Exception as erro:
            return False, f"Falha operacional ao tentar construir o arquivo do relatório CSV {erro}"
        