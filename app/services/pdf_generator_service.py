"""
Service para geração de PDFs de relatórios
"""
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from app.utils.exceptions import PDFGenerationError, ValidationError

logger = logging.getLogger(__name__)


class PDFGeneratorService:
    """
    Service para gerar PDFs de relatórios de NFe
    
    Este service é responsável por:
    - Gerar relatórios consolidados em formato PDF
    - Criar tabelas formatadas com dados das NFes
    - Aplicar estilos profissionais (cores, fontes, layout)
    - Gerenciar arquivos temporários (criação e limpeza)
    - Incluir totalizadores e estatísticas
    
    Utiliza a biblioteca ReportLab para geração de PDFs
    """
    
    def __init__(self):
        """
        Inicializa o serviço de geração de PDFs
        
        - Cria diretório temporário para armazenar PDFs (temp_pdfs/)
        - Configura estilos customizados (título, subtítulo, corpo)
        - Valida permissões de escrita
        
        Raises:
            PDFGenerationError: Se não conseguir criar diretório ou configurar estilos
        """
        try:
            self.temp_dir = Path("temp_pdfs")
            self.temp_dir.mkdir(exist_ok=True)
            logger.info(f"Diretório temporário criado/verificado: {self.temp_dir}")
        except Exception as e:
            logger.error(f"Erro ao criar diretório temporário: {e}", exc_info=True)
            raise PDFGenerationError(
                f"Erro ao criar diretório temporário: {e}",
                "❌ Erro ao preparar sistema para geração de PDF."
            )
        
        try:
            self.styles = getSampleStyleSheet()
            self._setup_custom_styles()
        except Exception as e:
            logger.error(f"Erro ao configurar estilos PDF: {e}", exc_info=True)
            raise PDFGenerationError(
                f"Erro ao configurar estilos: {e}",
                "❌ Erro ao inicializar gerador de PDF."
            )
    
    def _setup_custom_styles(self):
        """Configura estilos customizados para o PDF"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#444444'),
            spaceAfter=20,
            alignment=TA_LEFT,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#333333'),
            spaceAfter=12,
            alignment=TA_LEFT
        ))
    
    def generate_relatorio_consolidado(
        self,
        notas_fiscais: List[Dict[str, Any]],
        totalizadores: Dict[str, Any],
        user_name: str = "Usuário"
    ) -> str:
        """
        Gera PDF consolidado de todas as NFes
        
        Args:
            notas_fiscais: Lista de notas fiscais
            totalizadores: Dicionário com totalizadores
            user_name: Nome do usuário
            
        Returns:
            Caminho do arquivo PDF gerado
            
        Raises:
            ValidationError: Se os dados forem inválidos
            PDFGenerationError: Se houver erro ao gerar o PDF
        """
        try:
            # Validar dados de entrada
            if not isinstance(notas_fiscais, list):
                raise ValidationError(
                    f"notas_fiscais deve ser uma lista",
                    "❌ Erro nos dados para gerar PDF."
                )
            
            if not isinstance(totalizadores, dict):
                raise ValidationError(
                    f"totalizadores deve ser um dicionário",
                    "❌ Erro nos dados para gerar PDF."
                )
            
            logger.info(f"Gerando PDF para {len(notas_fiscais)} NFes")
            
            # Nome do arquivo
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"relatorio_nfe_{timestamp}.pdf"
            filepath = self.temp_dir / filename
            
            # Criar documento
            doc = SimpleDocTemplate(
                str(filepath),
                pagesize=A4,
                rightMargin=50,
                leftMargin=50,
                topMargin=50,
                bottomMargin=50
            )
            
            elements = []
            
            # Título
            title = Paragraph("Relatório de Notas Fiscais Eletrônicas", self.styles['CustomTitle'])
            elements.append(title)
            elements.append(Spacer(1, 0.2 * inch))
            
            # Informações
            data_geracao = datetime.now().strftime('%d/%m/%Y %H:%M')
            info_text = f"<b>Gerado por:</b> {user_name}<br/><b>Data:</b> {data_geracao}<br/><b>Total:</b> {len(notas_fiscais)}"
            info = Paragraph(info_text, self.styles['CustomBody'])
            elements.append(info)
            elements.append(Spacer(1, 0.3 * inch))
            
            # Tabela de NFes
            if notas_fiscais:
                subtitle = Paragraph("Listagem de Notas Fiscais", self.styles['CustomSubtitle'])
                elements.append(subtitle)
                elements.append(Spacer(1, 0.1 * inch))
                
                table_data = [['Data', 'Número', 'Emitente', 'Valor', 'Impostos']]
                
                for nfe in notas_fiscais:
                    table_data.append([
                        nfe.get('data_emissao', '-'),
                        nfe.get('numero', '-'),
                        nfe.get('emitente', '-')[:30],
                        f"R$ {nfe.get('valor_total', 0):,.2f}",
                        f"R$ {nfe.get('total_impostos', 0):,.2f}"
                    ])
                
                table = Table(table_data, colWidths=[70, 60, 200, 80, 80])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ]))
                
                elements.append(table)
                elements.append(Spacer(1, 0.3 * inch))
            
            # Totalizadores
            if totalizadores:
                subtitle_tot = Paragraph("Totalizadores", self.styles['CustomSubtitle'])
                elements.append(subtitle_tot)
                elements.append(Spacer(1, 0.1 * inch))
                
                tot_data = []
                if 'total_valor' in totalizadores:
                    tot_data.append(['Valor Total', f"R$ {totalizadores['total_valor']:,.2f}"])
                if 'total_impostos' in totalizadores:
                    tot_data.append(['Total Impostos', f"R$ {totalizadores['total_impostos']:,.2f}"])
                if 'valor_medio' in totalizadores:
                    tot_data.append(['Valor Médio', f"R$ {totalizadores['valor_medio']:,.2f}"])
                
                if tot_data:
                    tot_table = Table(tot_data, colWidths=[300, 190])
                    tot_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
                        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 11),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ]))
                    elements.append(tot_table)
            
            # Rodapé
            elements.append(Spacer(1, 0.5 * inch))
            footer = Paragraph(f"<i>Gerado em {data_geracao}</i>", self.styles['CustomBody'])
            elements.append(footer)
            
            # Gerar PDF
            doc.build(elements)
            logger.info(f"✅ PDF gerado: {filepath}")
            return str(filepath)
            
        except (ValidationError, PDFGenerationError):
            raise
        except Exception as e:
            logger.error(f"Erro ao gerar PDF: {e}", exc_info=True)
            raise PDFGenerationError(
                f"Erro inesperado: {e}",
                "❌ Erro inesperado ao gerar PDF."
            )
    
    def cleanup_file(self, filepath: str):
        """Remove arquivo temporário"""
        if not filepath:
            return
        
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"Arquivo removido: {filepath}")
        except Exception as e:
            logger.warning(f"Erro ao remover arquivo: {e}")
    
    def cleanup_old_files(self, max_age_hours: int = 24):
        """Remove arquivos antigos"""
        try:
            now = datetime.now()
            for file in self.temp_dir.glob("*.pdf"):
                age = now - datetime.fromtimestamp(file.stat().st_mtime)
                if age.total_seconds() > max_age_hours * 3600:
                    file.unlink()
                    logger.info(f"Arquivo antigo removido: {file}")
        except Exception as e:
            logger.error(f"Erro ao limpar arquivos: {e}")
