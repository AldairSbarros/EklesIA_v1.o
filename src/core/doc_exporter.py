import os
import io
import re
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT

def markdown_to_reportlab(text):
    """
    Converte marcação básica do Gemini (Markdown) para tags XML do ReportLab.
    """
    if not text: return ""
    
    # 1. Negrito: **texto** -> <b>texto</b>
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    
    # 2. Itálico: *texto* -> <i>texto</i>
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    
    # 3. Quebras de linha excessivas
    text = text.replace('\n', '<br/>')
    
    return text

def criar_pdf_personalizado(titulo, conteudo_texto, bibliografia=None, logo_path=None):
    """
    Gera um PDF profissional com Design Teológico.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    # --- ESTILOS ---
    styles = getSampleStyleSheet()
    
    # Estilo do Título
    style_titulo = ParagraphStyle(
        'EklesiaTitle',
        parent=styles['Heading1'],
        fontSize=24,
        leading=28,
        alignment=TA_CENTER,
        spaceAfter=20,
        textColor=colors.HexColor("#1A237E") # Azul Escuro Profundo
    )
    
    # Estilo dos Subtítulos (H2, H3)
    style_subtitulo = ParagraphStyle(
        'EklesiaSub',
        parent=styles['Heading2'],
        fontSize=14,
        leading=18,
        spaceBefore=15,
        spaceAfter=10,
        textColor=colors.HexColor("#BF00FF"), # Roxo da Marca
        fontName='Helvetica-Bold'
    )
    
    # Estilo de Texto Normal (Corpo)
    style_corpo = ParagraphStyle(
        'EklesiaBody',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        alignment=TA_JUSTIFY,
        spaceAfter=8
    )

    # Estilo de Citação/Versículo
    style_citacao = ParagraphStyle(
        'EklesiaQuote',
        parent=styles['Normal'],
        fontSize=10,
        leading=12,
        leftIndent=20,
        rightIndent=20,
        spaceBefore=10,
        spaceAfter=10,
        fontName='Helvetica-Oblique',
        textColor=colors.HexColor("#424242"),
        backColor=colors.HexColor("#F5F5F5"),
        borderPadding=10
    )

    story = []

    # 1. LOGO (Cabeçalho)
    if logo_path and os.path.exists(logo_path):
        try:
            # Ajusta tamanho do logo mantendo proporção (max 5cm largura)
            img = Image(logo_path, width=4*cm, height=1.5*cm, kind='proportional')
            img.hAlign = 'CENTER'
            story.append(img)
            story.append(Spacer(1, 10))
        except Exception:
            pass # Se der erro no logo, segue sem ele

    # 2. TÍTULO DO SERMÃO
    story.append(Paragraph(titulo, style_titulo))
    story.append(Spacer(1, 0.5*cm))
    
    # Linha divisória
    story.append(Paragraph("_" * 60, style_corpo))
    story.append(Spacer(1, 1*cm))

    # 3. PROCESSAMENTO DO CONTEÚDO
    linhas = conteudo_texto.split('\n')
    
    for linha in linhas:
        linha = linha.strip()
        if not linha:
            continue
            
        # Títulos (##)
        if linha.startswith('#'):
            clean_line = linha.replace('#', '').strip()
            # Remove asteriscos de bold se houver no título
            clean_line = clean_line.replace('**', '')
            story.append(Paragraph(clean_line, style_subtitulo))
            
        # Bullet Points
        elif linha.startswith('- ') or linha.startswith('* '):
            clean_line = markdown_to_reportlab(linha[2:])
            # Usa um bullet character
            story.append(Paragraph(f"• {clean_line}", style_corpo))
            
        # Citações (>)
        elif linha.startswith('>'):
            clean_line = markdown_to_reportlab(linha[1:])
            story.append(Paragraph(clean_line, style_citacao))
            
        # Texto Normal
        else:
            clean_line = markdown_to_reportlab(linha)
            story.append(Paragraph(clean_line, style_corpo))

    # 4. RODAPÉ E FINALIZAÇÃO
    story.append(Spacer(1, 2*cm))
    
    # Bibliografia (Se houver)
    if bibliografia:
        story.append(Paragraph("<b>FONTES CONSULTADAS:</b>", style_subtitulo))
        for fonte in bibliografia:
            story.append(Paragraph(f"- {fonte}", style_citacao))

    # Rodapé fixo
    def add_footer(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.grey)
        page_num = canvas.getPageNumber()
        text = "Gerado por Inteligência Artificial EklesIA | eklesia.app.br"
        canvas.drawCentredString(A4[0]/2.0, 1.0*cm, text)
        canvas.drawRightString(A4[0] - 2*cm, 1.0*cm, f"Pág. {page_num}")
        canvas.restoreState()

    # Gera o PDF
    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    buffer.seek(0)
    return buffer

def criar_docx_personalizado(titulo, conteudo, bibliografia=None):
    """
    Placeholder para DOCX. O PDF é o foco principal agora.
    Retorna None para forçar o uso do PDF na UI por enquanto.
    """
    return None