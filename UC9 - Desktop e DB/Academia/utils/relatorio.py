"""Módulo dsv utilizado para trabalhar com relatórios em formato CSV e Excel."""
import csv
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from persistencia import Persistencia

def exportar_excel(caminho,titulo,cabecalho,linhas):
    # Cria um novo arquivo Excel na memoria
    wb=Workbook()
    # Obtém a planilha ativa criada automaticamente pelo workbook
    ws=wb.active
    """Define o nome da planilha. O excel permite nomes de planilhas com até 31 caracteres"""
    ws.title=titulo[:31]
    # Adicionna os titulos das colunas na primeira linha da planilha
    ws.append(cabecalho)
    for celula in ws[1]:
        celula.font=Font(bold=True, color="#FFFFFF")
        celula.fill=PatternFill(start_color="#4F81BD", end_color="#4F81BD", fill_type="solid")
    
    for linha in linhas:
        ws.append([str(valor) if valor is not None else "" for valor in linha])
    
    ws.freeze_panes="A2"  # Congela a primeira linha
    ws.auto_filter.ref=ws.dimensions  # Adiciona filtro automático

    for coluna in ws.colunas:
        letra =coluna[0].column_letter
        largura= min(
            max(
                max(len(str(c.value)) for c in coluna) +2,
                12
            ),
            40
        )
        # Aplica a largura calculada para cada coluna
        ws.column_dimensions[letra].width=largura
    
    ws.save(caminho)

def exportar_pdf(caminho,titulo,cabecalho,linhas):
    # Cria um documento PDF
    doc=SimpleDocTemplate(caminho, pagesize=landscape(A4), rightMargin=24,leftMargin=24,topMargin=24,bottomMargin=24)
    estilos=getSampleStyleSheet()
    conteudo=[Paragraph(titulo, estilos["Title"]), Spacer(1, 16)]
    tabela_dados=[cabecalho]+[[str(v) if v is not None else "" for v in linha] for linha in linhas]
    tabela=Table(tabela_dados, repeatRows=1)
    tabela.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4F81BD")),
                                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                                   ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                                   ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                                   ("FONTSIZE", (0, 0), (-1, 0), 12),
                                   ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                                   ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#D9E1F2")),
                                   ("GRID", (0, 0), (-1, -1), 1, colors.black),
                                   ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                   ("FONTSIZE", (0, 1), (-1, -1), 10),
                                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#D9E1F2")])
    ]))
    conteudo.append(tabela)
    doc.build(conteudo)

def linhas_json(nome, campos):
    return[
        [
            registro.get("id",""),
            *[
                registro.get(campo,"")
                for campo in campos
            ]
        ]
        for registro in Persistencia.listar(nome)
    ]