# Importa o módulo csv, utilizado para trabalhar com arquivos no formato CSV.
import csv

# Importa os tamanhos de página A4 e a função landscape, que deixa a página na horizontal.
from reportlab.lib.pagesizes import A4, landscape

# Importa os componentes utilizados para criar documentos PDF, tabelas, textos e espaçamentos.
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

# Importa recursos de cores utilizados para personalizar o documento PDF.
from reportlab.lib import colors

# Importa a função que fornece estilos de texto prontos para documentos PDF.
from reportlab.lib.styles import getSampleStyleSheet

# Importa a classe Workbook, utilizada para criar arquivos do Excel.
from openpyxl import Workbook

# Importa Font e PatternFill, utilizados para formatar fontes e preenchimentos das células do Excel.
from openpyxl.styles import Font, PatternFill

# Importa a classe Persistencia, responsável por acessar os dados armazenados em arquivos JSON.
from utils.persistencia import Persistencia


# Define a função que exporta os dados para um arquivo Excel.
# caminho indica onde o arquivo será salvo.
# titulo define o nome da planilha.
# cabecalhos contém os títulos das colunas.
# linhas contém os registros que serão exportados.
def exportar_excel(caminho, titulo, cabecalhos, linhas):

    # Cria um novo arquivo Excel na memória.
    wb = Workbook()

    # Obtém a planilha ativa criada automaticamente pelo Workbook.
    ws = wb.active

    # Define o nome da planilha.
    # O Excel permite nomes de planilha com até 31 caracteres.
    ws.title = titulo[:31]

    # Adiciona os títulos das colunas na primeira linha da planilha.
    ws.append(cabecalhos)

    # Percorre todas as células da primeira linha, onde estão os cabeçalhos.
    for celula in ws[1]:

        # Define a fonte dos cabeçalhos em negrito e na cor branca.
        celula.font = Font(bold=True, color="FFFFFF")

        # Define o preenchimento dos cabeçalhos com uma cor de fundo azul-acinzentada.
        celula.fill = PatternFill("solid", fgColor="263746")

    # Percorre todas as linhas de dados que serão adicionadas à planilha.
    for linha in linhas:

        # Adiciona uma linha à planilha.
        # Converte os valores para texto e substitui valores None por textos vazios.
        # Isso evita que valores None apareçam literalmente no arquivo exportado.
        ws.append([str(valor) if valor is not None else "" for valor in linha])

    # Congela a primeira linha da planilha.
    # Assim, os cabeçalhos continuam visíveis ao rolar a planilha para baixo.
    ws.freeze_panes = "A2"

    # Ativa os filtros automáticos em toda a área preenchida da planilha.
    # Isso permite filtrar e organizar os registros no Excel.
    ws.auto_filter.ref = ws.dimensions

    # Percorre as colunas da planilha para ajustar suas larguras automaticamente.
    for coluna in ws.columns:

        # Obtém a letra correspondente à coluna, como A, B, C ou D.
        letra = coluna[0].column_letter

        # Calcula a largura adequada para a coluna.
        # Mede o tamanho do maior conteúdo da coluna e adiciona dois espaços.
        # A largura mínima será 12 e a máxima será 40.
        largura = min(
            max(
                max(len(str(c.value or "")) for c in coluna) + 2,
                12
            ),
            40
        )

        # Aplica a largura calculada à coluna correspondente.
        ws.column_dimensions[letra].width = largura

    # Salva o arquivo Excel no caminho informado pela função.
    wb.save(caminho)


# Define a função responsável por exportar os dados para um arquivo PDF.
# Recebe o caminho de destino, o título, os cabeçalhos e as linhas de dados.
def exportar_pdf(caminho, titulo, cabecalhos, linhas):

    # Cria o documento PDF com orientação horizontal e tamanho A4.
    # As margens direita, esquerda, superior e inferior são de 24 pontos.
    doc = SimpleDocTemplate(
        caminho,  # Define o caminho onde o PDF será salvo.
        pagesize=landscape(A4),  # Define a página A4 na orientação horizontal.
        rightMargin=24,  # Define a margem direita.
        leftMargin=24,  # Define a margem esquerda.
        topMargin=24,  # Define a margem superior.
        bottomMargin=24  # Define a margem inferior.
    )

    # Carrega os estilos de texto padrão disponibilizados pelo ReportLab.
    estilos = getSampleStyleSheet()

    # Cria a lista inicial de elementos do PDF.
    # Paragraph adiciona o título usando o estilo Title.
    # Spacer adiciona um espaço vertical de 16 pontos após o título.
    conteudo = [
        Paragraph(titulo, estilos["Title"]),
        Spacer(1, 16)
    ]

    # Cria a estrutura de dados da tabela.
    # A primeira linha contém os cabeçalhos.
    # As demais linhas contêm os registros convertidos para texto.
    # Valores None são substituídos por textos vazios.
    tabela_dados = [
        cabecalhos
    ] + [
        [str(v) if v is not None else "" for v in linha]
        for linha in linhas
    ]

    # Cria a tabela do PDF com os dados preparados.
    # repeatRows=1 repete a primeira linha como cabeçalho em novas páginas.
    tabela = Table(tabela_dados, repeatRows=1)

    # Define as regras de aparência da tabela.
    tabela.setStyle(TableStyle([

        # Define o fundo do cabeçalho com a cor azul-acinzentada #263746.
        # (0, 0) representa a primeira coluna da primeira linha.
        # (-1, 0) representa a última coluna da primeira linha.
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263746")),

        # Define a cor branca para o texto de todas as células do cabeçalho.
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        # Define a fonte do cabeçalho como Helvetica em negrito.
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        # Adiciona linhas de grade cinzas com espessura de 0,4 ponto.
        # A regra abrange todas as células da tabela.
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),

        # Alinha o conteúdo das células ao topo.
        ("VALIGN", (0, 0), (-1, -1), "TOP"),

        # Define o tamanho da fonte como 8 pontos em toda a tabela.
        ("FONTSIZE", (0, 0), (-1, -1), 8),

        # Alterna as cores de fundo das linhas de dados.
        # A primeira cor é branca e a segunda é um cinza muito claro.
        # A alternância facilita a leitura dos registros.
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F2F4F6")
        ]),

    ]))

    # Adiciona a tabela à lista de elementos que serão incluídos no PDF.
    conteudo.append(tabela)

    # Gera o documento PDF com o título, o espaçamento e a tabela.
    doc.build(conteudo)


# Define uma função para transformar registros JSON em linhas prontas para exportação.
# nome identifica o conjunto de dados que será consultado.
# campos contém os nomes dos campos que devem aparecer após o ID.
def linhas_json(nome, campos):

    # Percorre todos os registros retornados pela classe Persistencia.
    # Para cada registro, cria uma lista começando pelo ID.
    # O ID será uma string vazia se não existir.
    # Em seguida, inclui os valores dos campos solicitados.
    # Campos ausentes também recebem strings vazias.
    return [
        [
            registro.get("id", ""),
            *[
                registro.get(campo, "")
                for campo in campos
            ]
        ]
        for registro in Persistencia.listar(nome)
    ]