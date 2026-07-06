import os
import unicodedata
from datetime import datetime
import pandas as pd

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from app.models.model import ConversionModel

try:
    font_path = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'arial.ttf')
    font_bold_path = os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', 'arialbd.ttf')
    if os.path.exists(font_path) and os.path.exists(font_bold_path):
        pdfmetrics.registerFont(TTFont('Arial', font_path))
        pdfmetrics.registerFont(TTFont('Arial-Bold', font_bold_path))
        FONT_NAME = 'Arial'
        FONT_BOLD_NAME = 'Arial-Bold'
    else:
        FONT_NAME = 'Helvetica'
        FONT_BOLD_NAME = 'Helvetica-Bold'
except Exception:
    FONT_NAME = 'Helvetica'
    FONT_BOLD_NAME = 'Helvetica-Bold'


class NumberedCanvas(canvas.Canvas):
    """Canvas customizado para desenhar cabeçalhos e rodapés dinâmicos com paginação total."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, page_count):
        self.saveState()
        
        self.setFont(FONT_BOLD_NAME, 8)
        self.setFillColor(colors.HexColor("#4A5568"))
        self.drawString(36, 805, "LISTA DE RAMAIS")
        
        self.setFont(FONT_NAME, 8)
        current_time = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.drawRightString(559, 805, f"Gerado em: {current_time}")
        
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(36, 797, 559, 797)
      
        self.line(36, 45, 559, 45)
        
        self.drawString(36, 32, "RamalConverter - Sistema de Lista de Ramais")
        page_text = f"Página {self._pageNumber} de {page_count}"
        self.drawRightString(559, 32, page_text)
        
        self.restoreState()


class PDFService:
    """Serviço responsável por ler, estruturar, ordenar e exportar ramais em formato PDF."""

    def _extract_contacts(self, df: pd.DataFrame, model: ConversionModel) -> pd.DataFrame:
        """Extrai os contatos do DataFrame com base no mapeamento atual do modelo."""
        mode = getattr(model, 'mode', 'custom')
        
        if mode == "simplified":
            # Modo simplificado (IntraNet)
            src_num = model.mappings.get('Numero')
            src_name = model.mappings.get('Nome/Descricao')
            if src_num and src_num in df.columns:
                ramais = df[src_num].fillna("").astype(str).apply(
                    lambda x: x[:-2] if x.endswith('.0') else x
                ).str.strip().tolist()
            else:
                ramais = [""] * len(df)
                
            names = []
            sectors = []
            if src_name and src_name in df.columns:
                for _, val in df[src_name].fillna("").astype(str).items():
                    val = val.strip()
                    parts = [p.strip() for p in val.split('-')]
                    if len(parts) == 2:
                        sectors.append(parts[0])
                        names.append(parts[1])
                    else:
                        sectors.append("Geral")
                        names.append(val)
            else:
                names = [""] * len(df)
                sectors = ["Sem Setor"] * len(df)
                
            contacts_df = pd.DataFrame({
                'Nome': names,
                'Ramal': ramais,
                'Setor': sectors
            })
        else:
            # Modo customizado (MicroSIP)
            src_num = model.mappings.get('Number')
            src_name = model.mappings.get('Name')
            if src_name and src_name in df.columns:
                names = df[src_name].fillna("").astype(str).str.strip().tolist()
            else:
                first_name_col = model.mappings.get('First Name')
                last_name_col = model.mappings.get('Last Name')
                if first_name_col and first_name_col in df.columns:
                    fn = df[first_name_col].fillna("").astype(str)
                    ln = df[last_name_col].fillna("").astype(str) if last_name_col and last_name_col in df.columns else ""
                    names = (fn + " " + ln).str.strip().tolist()
                else:
                    names = [""] * len(df)
            if src_num and src_num in df.columns:
                ramais = df[src_num].fillna("").astype(str).apply(
                    lambda x: x[:-2] if x.endswith('.0') else x
                ).str.strip().tolist()
            else:
                phone_col = model.mappings.get('Phone Number')
                mobile_col = model.mappings.get('Mobile Number')
                if phone_col and phone_col in df.columns:
                    ramais = df[phone_col].fillna("").astype(str).str.strip().tolist()
                elif mobile_col and mobile_col in df.columns:
                    ramais = df[mobile_col].fillna("").astype(str).str.strip().tolist()
                else:
                    ramais = [""] * len(df)
            
            # Tenta encontrar coluna de setor de forma dinâmica
            sector_col = None
            for col in df.columns:
                if col.lower() in ['setor', 'sector', 'departamento', 'department', 'depto']:
                    sector_col = col
                    break
            
            if sector_col:
                sectors = df[sector_col].fillna("Geral").astype(str).str.strip().tolist()
            else:
                sectors = ["Geral"] * len(df)
                
            contacts_df = pd.DataFrame({
                'Nome': names,
                'Ramal': ramais,
                'Setor': sectors
            })
            
        for col in contacts_df.columns:
            contacts_df[col] = contacts_df[col].apply(
                lambda s: unicodedata.normalize('NFC', s) if isinstance(s, str) else s
            )
            
        contacts_df = contacts_df[
            (contacts_df['Nome'] != "") | (contacts_df['Ramal'] != "")
        ]
        
        return contacts_df

    def generate_pdf(self, df: pd.DataFrame, model: ConversionModel, sort_by: str, output_path: str):
        """Processa a lista de ramais e exporta para o caminho PDF indicado."""
        # 1. Extração
        contacts_df = self._extract_contacts(df, model)
        
        if contacts_df.empty:
            raise ValueError("Nenhum dado válido de contato encontrado para gerar o PDF.")

        # 2. Ordenação
        if sort_by == 'alphabetical':
            contacts_df = contacts_df.sort_values(
                by='Nome', key=lambda col: col.str.lower()
            )
        elif sort_by == 'sector':
            contacts_df = contacts_df.sort_values(
                by=['Setor', 'Nome'], key=lambda col: col.str.lower()
            )
        else:
            raise ValueError(f"Opção de ordenação inválida: {sort_by}")

        data_table = []
        data_table.append(["Setor", "Nome do Colaborador", "Ramal"])
        
        last_sector = None
        
        for _, row in contacts_df.iterrows():
            current_sector = row['Setor'] or "Geral"
            current_name = row['Nome']
            current_number = row['Ramal']
                        
            if sort_by == 'sector':
                if current_sector == last_sector:
                    sector_display = ""
                else:
                    sector_display = current_sector
                    last_sector = current_sector
            else:
                sector_display = current_sector
                
            data_table.append([sector_display, current_name, current_number])

        # 4. Geração do Documento PDF
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            leftMargin=36,  
            rightMargin=36,  
            topMargin=54,     
            bottomMargin=54    
        )
        
        styles = getSampleStyleSheet()
        header_style = ParagraphStyle(
            name='TableHeaderStyle',
            fontName=FONT_BOLD_NAME,
            fontSize=10,
            textColor=colors.HexColor("#FFFFFF"),
            alignment=0 
        )
        
        cell_style = ParagraphStyle(
            name='TableCellStyle',
            fontName=FONT_NAME,
            fontSize=9,
            textColor=colors.HexColor("#2D3748"),
            alignment=0 # Esquerda
        )
        
        cell_bold_style = ParagraphStyle(
            name='TableCellBoldStyle',
            fontName=FONT_BOLD_NAME,
            fontSize=9,
            textColor=colors.HexColor("#1A202C"),
            alignment=0 # Esquerda
        )

        formatted_table_data = []
        
        # Processa a primeira linha (Cabeçalho)
        formatted_table_data.append([
            Paragraph(col, header_style) for col in data_table[0]
        ])
        
        # Processa as linhas de conteúdo
        for row_idx, row in enumerate(data_table[1:], start=1):
            row_cells = []
            for col_idx, col in enumerate(row):
                if col_idx == 0 and col != "":
                    row_cells.append(Paragraph(col, cell_bold_style))
                else:
                    row_cells.append(Paragraph(col, cell_style))
            formatted_table_data.append(row_cells)
        col_widths = [190, 243, 90]
        
        table = Table(formatted_table_data, colWidths=col_widths, repeatRows=1)
        
        t_style = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1A365D")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ]
        
        for i in range(1, len(formatted_table_data)):
            bg_color = colors.HexColor("#F7FAFC") if i % 2 == 1 else colors.HexColor("#FFFFFF")
            t_style.append(('BACKGROUND', (0, i), (-1, i), bg_color))
            t_style.append(('LINEBELOW', (0, i), (-1, i), 0.5, colors.HexColor("#E2E8F0")))
            t_style.append(('TOPPADDING', (0, i), (-1, i), 5))
            t_style.append(('BOTTOMPADDING', (0, i), (-1, i), 5))
            
        table.setStyle(TableStyle(t_style))
        story = []
        
        title_style = ParagraphStyle(
            name='MainTitleStyle',
            fontName=FONT_BOLD_NAME,
            fontSize=16,
            textColor=colors.HexColor("#1A365D"),
            spaceAfter=15
        )
        title_text = "LISTA DE RAMAIS"
        if model.fixed_values.get('Unidade'):
            title_text += f" - UNIDADE {model.fixed_values.get('Unidade').upper()}"
        
        story.append(Paragraph(title_text, title_style))
        story.append(Spacer(1, 10))
        story.append(table)
        
        # Gera o PDF
        doc.build(story, canvasmaker=NumberedCanvas)
