"""
Script para convertir el manual de usuario de Markdown a PDF
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted
from reportlab.lib.colors import HexColor
from pathlib import Path
import re

def convert_md_to_pdf(md_file, pdf_file):
    """Convierte un archivo Markdown a PDF con estilo."""
    
    # Leer el archivo Markdown
    with open(md_file, 'r', encoding='utf-8') as f:
        md_lines = f.readlines()
    
    # Crear PDF
    doc = SimpleDocTemplate(
        str(pdf_file),
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    
    # Estilo para título principal
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=HexColor('#2980b9'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Estilos para encabezados
    h1_style = ParagraphStyle(
        'CustomH1',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=HexColor('#2c3e50'),
        spaceAfter=12,
        spaceBefore=20,
        fontName='Helvetica-Bold',
        borderWidth=2,
        borderColor=HexColor('#3498db'),
        borderPadding=5
    )
    
    h2_style = ParagraphStyle(
        'CustomH2',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=HexColor('#34495e'),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold',
        leftIndent=10,
        borderWidth=1,
        borderColor=HexColor('#3498db'),
        borderPadding=3
    )
    
    h3_style = ParagraphStyle(
        'CustomH3',
        parent=styles['Heading3'],
        fontSize=12,
        textColor=HexColor('#555555'),
        spaceAfter=8,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    h4_style = ParagraphStyle(
        'CustomH4',
        parent=styles['Heading4'],
        fontSize=11,
        textColor=HexColor('#666666'),
        spaceAfter=6,
        spaceBefore=10,
        fontName='Helvetica-Bold'
    )
    
    # Estilo para texto normal
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_JUSTIFY,
        spaceAfter=6
    )
    
    # Estilo para código
    code_style = ParagraphStyle(
        'CustomCode',
        parent=styles['Code'],
        fontSize=8,
        fontName='Courier',
        textColor=HexColor('#333333'),
        backColor=HexColor('#f4f4f4'),
        borderWidth=1,
        borderColor=HexColor('#ddd'),
        borderPadding=5,
        leftIndent=10
    )
    
    # Construir el documento
    story = []
    is_first_h1 = True
    in_code_block = False
    code_lines = []
    
    for line in md_lines:
        line = line.rstrip()
        
        # Detectar bloques de código
        if line.startswith('```'):
            if in_code_block:
                # Fin del bloque de código
                code_text = '\n'.join(code_lines)
                story.append(Preformatted(code_text, code_style))
                story.append(Spacer(1, 0.3*cm))
                code_lines = []
                in_code_block = False
            else:
                # Inicio del bloque de código
                in_code_block = True
            continue
        
        if in_code_block:
            code_lines.append(line)
            continue
        
        # Línea vacía
        if not line.strip():
            if story and not isinstance(story[-1], Spacer):
                story.append(Spacer(1, 0.2*cm))
            continue
        
        # Encabezados
        if line.startswith('# '):
            if not is_first_h1:
                story.append(PageBreak())
            text = line[2:].strip()
            # Eliminar emojis básicos
            text = re.sub(r'[📘🎯📋🚀🏠👥🏖️🏥📅📊🔧📈🔍📚📞📝]', '', text).strip()
            if is_first_h1:
                story.append(Paragraph(text, title_style))
                is_first_h1 = False
            else:
                story.append(Paragraph(text, h1_style))
            story.append(Spacer(1, 0.3*cm))
            continue
        
        if line.startswith('## '):
            text = line[3:].strip()
            text = re.sub(r'[📘🎯📋🚀🏠👥🏖️🏥📅📊🔧📈🔍📚📞📝⚙️🐛]', '', text).strip()
            story.append(Paragraph(text, h2_style))
            story.append(Spacer(1, 0.2*cm))
            continue
        
        if line.startswith('### '):
            text = line[4:].strip()
            text = re.sub(r'[📘🎯📋🚀🏠👥🏖️🏥📅📊🔧📈🔍📚📞📝⚙️🐛]', '', text).strip()
            story.append(Paragraph(text, h3_style))
            story.append(Spacer(1, 0.15*cm))
            continue
        
        if line.startswith('#### '):
            text = line[5:].strip()
            text = re.sub(r'[📘🎯📋🚀🏠👥🏖️🏥📅📊🔧📈🔍📚📞📝⚙️🐛]', '', text).strip()
            story.append(Paragraph(text, h4_style))
            story.append(Spacer(1, 0.1*cm))
            continue
        
        # Línea horizontal
        if line.strip() in ['---', '***', '___']:
            story.append(Spacer(1, 0.5*cm))
            continue
        
        # Listas
        if line.startswith('- ') or line.startswith('* '):
            text = '• ' + line[2:].strip()
            text = re.sub(r'[📘🎯📋🚀🏠👥🏖️🏥📅📊🔧📈🔍📚📞📝⚙️🐛]', '', text).strip()
            story.append(Paragraph(text, normal_style))
            continue
        
        if re.match(r'^\d+\. ', line):
            text = line.strip()
            text = re.sub(r'[📘🎯📋🚀🏠👥🏖️🏥📅📊🔧📈🔍📚📞📝⚙️🐛◀▶✅🗑️✏️❌✉️➕🔄💾]', '', text).strip()
            story.append(Paragraph(text, normal_style))
            continue
        
        # Texto normal
        text = line.strip()
        if text:
            # Eliminar emojis
            text = re.sub(r'[📘🎯📋🚀🏠👥🏖️🏥📅📊🔧📈🔍📚📞📝⚙️🐛◀▶✅🗑️✏️❌✉️➕🔄💾]', '', text)
            # Hacer negrita
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            # Hacer itálica
            text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
            if text.strip():
                story.append(Paragraph(text, normal_style))
    
    # Generar PDF
    print("📄 Convirtiendo Markdown a PDF...")
    doc.build(story)
    print(f"✅ PDF creado exitosamente: {pdf_file}")

if __name__ == "__main__":
    # Rutas
    md_file = Path("dist/MiCurro/MANUAL_USUARIO.md")
    pdf_file = Path("dist/MiCurro/MANUAL_USUARIO.pdf")
    
    # Convertir
    try:
        convert_md_to_pdf(md_file, pdf_file)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
