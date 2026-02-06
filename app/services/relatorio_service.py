"""
Service para gerar relatórios de NFe
"""
import logging
from typing import Dict, Any, List
from sqlalchemy import func, extract
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.db_models import NotaFiscal, ItemNota, ImpostoNota

logger = logging.getLogger(__name__)


class RelatorioService:
    """
    Service para gerar relatórios estatísticos de NFe
    
    Este service é responsável por:
    - Gerar relatórios de impostos (totais por tipo: ICMS, IPI, PIS, COFINS)
    - Gerar relatórios de itens (ranking dos mais comprados)
    - Gerar relatórios por período (notas por mês/ano)
    - Calcular resumos gerais (totalizadores)
    - Executar queries otimizadas com agregações
    
    Utiliza SQLAlchemy async para consultas eficientes ao banco
    """
    
    def __init__(self, db: AsyncSession):
        """
        Inicializa o service
        
        Args:
            db: Sessão assíncrona do SQLAlchemy
        """
        self.db = db
    
    async def total_impostos(self, telegram_user_id: int = None) -> Dict[str, Any]:
        """
        Calcula o total de impostos por tipo
        
        Args:
            telegram_user_id: Filtrar por usuário (opcional)
            
        Returns:
            Dicionário com totais por tipo de imposto
        """
        try:
            # Query para somar impostos por tipo
            query = select(
                ImpostoNota.tipo_imposto,
                func.sum(ImpostoNota.valor).label('total'),
                func.count(ImpostoNota.id).label('quantidade')
            ).select_from(ImpostoNota)
            
            # Filtrar por usuário se especificado
            if telegram_user_id:
                query = query.join(NotaFiscal).where(
                    NotaFiscal.telegram_user_id == telegram_user_id
                )
            
            query = query.group_by(ImpostoNota.tipo_imposto)
            
            result = await self.db.execute(query)
            impostos = result.all()
            
            # Calcular total geral
            total_geral = sum(imp.total for imp in impostos if imp.total)
            
            return {
                'impostos': [
                    {
                        'tipo': imp.tipo_imposto,
                        'total': float(imp.total or 0),
                        'quantidade': imp.quantidade
                    }
                    for imp in impostos
                ],
                'total_geral': float(total_geral)
            }
            
        except Exception as e:
            logger.error(f"Erro ao calcular total de impostos: {e}")
            raise
    
    async def total_itens(self, telegram_user_id: int = None) -> Dict[str, Any]:
        """
        Calcula estatísticas de itens
        
        Args:
            telegram_user_id: Filtrar por usuário (opcional)
            
        Returns:
            Dicionário com estatísticas de itens
        """
        try:
            # Query para contar itens
            query = select(
                func.count(ItemNota.id).label('total_itens'),
                func.sum(ItemNota.quantidade).label('quantidade_total'),
                func.sum(ItemNota.valor_total).label('valor_total')
            ).select_from(ItemNota)
            
            # Filtrar por usuário se especificado
            if telegram_user_id:
                query = query.join(NotaFiscal).where(
                    NotaFiscal.telegram_user_id == telegram_user_id
                )
            
            result = await self.db.execute(query)
            stats = result.first()
            
            # Top 5 produtos mais comprados
            query_top = select(
                ItemNota.descricao,
                func.sum(ItemNota.quantidade).label('total_quantidade'),
                func.sum(ItemNota.valor_total).label('total_valor')
            ).select_from(ItemNota)
            
            if telegram_user_id:
                query_top = query_top.join(NotaFiscal).where(
                    NotaFiscal.telegram_user_id == telegram_user_id
                )
            
            query_top = query_top.group_by(ItemNota.descricao).order_by(
                func.sum(ItemNota.quantidade).desc()
            ).limit(5)
            
            result_top = await self.db.execute(query_top)
            top_produtos = result_top.all()
            
            return {
                'total_itens': stats.total_itens or 0,
                'quantidade_total': float(stats.quantidade_total or 0),
                'valor_total': float(stats.valor_total or 0),
                'top_produtos': [
                    {
                        'descricao': prod.descricao[:50],
                        'quantidade': float(prod.total_quantidade),
                        'valor': float(prod.total_valor)
                    }
                    for prod in top_produtos
                ]
            }
            
        except Exception as e:
            logger.error(f"Erro ao calcular total de itens: {e}")
            raise
    
    async def notas_por_mes(self, telegram_user_id: int = None) -> Dict[str, Any]:
        """
        Agrupa notas por mês/ano
        
        Args:
            telegram_user_id: Filtrar por usuário (opcional)
            
        Returns:
            Dicionário com notas agrupadas por mês
        """
        try:
            # Query para agrupar por mês/ano
            query = select(
                extract('year', NotaFiscal.data_emissao).label('ano'),
                extract('month', NotaFiscal.data_emissao).label('mes'),
                func.count(NotaFiscal.id).label('quantidade'),
                func.sum(NotaFiscal.valor_total).label('valor_total')
            ).select_from(NotaFiscal)
            
            # Filtrar por usuário se especificado
            if telegram_user_id:
                query = query.where(NotaFiscal.telegram_user_id == telegram_user_id)
            
            query = query.group_by('ano', 'mes').order_by('ano', 'mes')
            
            result = await self.db.execute(query)
            notas_mes = result.all()
            
            # Nomes dos meses
            meses = [
                'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
                'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'
            ]
            
            # Calcular totais
            total_notas = sum(n.quantidade for n in notas_mes)
            total_valor = sum(n.valor_total for n in notas_mes if n.valor_total)
            
            return {
                'notas_por_mes': [
                    {
                        'ano': int(n.ano),
                        'mes': int(n.mes),
                        'mes_nome': meses[int(n.mes) - 1],
                        'quantidade': n.quantidade,
                        'valor_total': float(n.valor_total or 0)
                    }
                    for n in notas_mes
                ],
                'total_notas': total_notas,
                'total_valor': float(total_valor)
            }
            
        except Exception as e:
            logger.error(f"Erro ao agrupar notas por mês: {e}")
            raise
    
    async def resumo_geral(self, telegram_user_id: int = None) -> Dict[str, Any]:
        """
        Gera um resumo geral de todas as NFes
        
        Args:
            telegram_user_id: Filtrar por usuário (opcional)
            
        Returns:
            Dicionário com resumo geral
        """
        try:
            # Query para resumo de notas
            query = select(
                func.count(NotaFiscal.id).label('total_notas'),
                func.sum(NotaFiscal.valor_total).label('valor_total'),
                func.avg(NotaFiscal.valor_total).label('valor_medio'),
                func.min(NotaFiscal.data_emissao).label('primeira_nota'),
                func.max(NotaFiscal.data_emissao).label('ultima_nota')
            ).select_from(NotaFiscal)
            
            if telegram_user_id:
                query = query.where(NotaFiscal.telegram_user_id == telegram_user_id)
            
            result = await self.db.execute(query)
            resumo = result.first()
            
            return {
                'total_notas': resumo.total_notas or 0,
                'valor_total': float(resumo.valor_total or 0),
                'valor_medio': float(resumo.valor_medio or 0),
                'primeira_nota': resumo.primeira_nota,
                'ultima_nota': resumo.ultima_nota
            }
            
        except Exception as e:
            logger.error(f"Erro ao gerar resumo geral: {e}")
            raise
