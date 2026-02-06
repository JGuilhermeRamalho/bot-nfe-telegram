"""
Service para processar NFe e salvar no banco
"""
import logging
from typing import Dict, Any
from datetime import datetime
from sqlalchemy import text
from app.utils.nfe_parser import NFeXMLParser
from app.utils.exceptions import InvalidXMLError, ValidationError, DatabaseError, ProcessingError
from app.models.db_models import (
    NotaFiscal, ItemNota, ImpostoNota, 
    StatusNotaEnum, TipoImpostoEnum
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

logger = logging.getLogger(__name__)


class NFeProcessorService:
    """
    Service para processar XML de NFe e salvar no banco de dados
    
    Este service é responsável por:
    - Fazer parse do XML usando NFeXMLParser
    - Validar os dados extraídos
    - Salvar NFe, itens e impostos no banco de dados
    - Garantir integridade (rollback em caso de erro)
    - Evitar duplicação de NFes (chave de acesso única)
    
    Utiliza transações assíncronas para melhor performance
    """
    
    def __init__(self, db: AsyncSession = None):
        """
        Inicializa o service
        
        Args:
            db: Sessão assíncrona do SQLAlchemy (opcional)
                Se não fornecida, apenas faz parse sem salvar no banco
        """
        self.db = db
        self.parser = NFeXMLParser()
    
    async def process_xml(
        self, 
        xml_content: str, 
        telegram_user_id: int = None
    ) -> Dict[str, Any]:
        """
        Processa um XML de NFe e salva no banco
        
        Args:
            xml_content: Conteúdo do arquivo XML
            telegram_user_id: ID do usuário do Telegram
            
        Returns:
            Dicionário com os dados da NFe processada
            
        Raises:
            InvalidXMLError: Se o XML for inválido
            ValidationError: Se os dados forem inválidos
            DatabaseError: Se houver erro no banco
        """
        nfe_data = None
        
        try:
            # Parse do XML (pode lançar InvalidXMLError ou ValidationError)
            logger.info("Iniciando parse do XML da NFe")
            nfe_data = self.parser.parse(xml_content)
            logger.info(f"Parse concluído: NFe {nfe_data['numero']}/{nfe_data['serie']}")
            
            # Se não tiver conexão com banco, retornar apenas os dados
            if not self.db:
                logger.warning("Sem conexão com banco, retornando apenas dados parseados")
                return nfe_data
            
            # Verificar se banco está acessível
            try:
                await self.db.execute(text("SELECT 1"))
            except Exception as e:
                logger.error(f"Erro ao conectar com banco de dados: {e}", exc_info=True)
                raise DatabaseError(
                    f"Erro de conexão com banco: {e}",
                    "❌ Não foi possível conectar ao banco de dados. Tente novamente mais tarde."
                )
            
            # Salvar no banco
            logger.info(f"Salvando NFe no banco: {nfe_data['numero']}")
            
            try:
                nota_fiscal = await self._save_nota_fiscal(nfe_data, telegram_user_id)
                
                # Salvar itens
                if nfe_data.get('itens'):
                    logger.info(f"Salvando {len(nfe_data['itens'])} itens")
                    await self._save_itens(nota_fiscal.id, nfe_data['itens'])
                
                # Salvar impostos
                if nfe_data.get('impostos'):
                    logger.info(f"Salvando {len(nfe_data['impostos'])} impostos")
                    await self._save_impostos(nota_fiscal.id, nfe_data['impostos'])
                
                await self.db.commit()
                logger.info(f"✅ NFe {nfe_data['numero']} processada com sucesso (ID: {nota_fiscal.id})")
                
            except IntegrityError as e:
                await self.db.rollback()
                logger.error(f"Erro de integridade ao salvar NFe: {e}", exc_info=True)
                
                # Verificar se é chave duplicada
                if 'chave_acesso' in str(e):
                    raise DatabaseError(
                        f"Chave de acesso duplicada: {nfe_data['chave_acesso']}",
                        "❌ Esta NFe já foi cadastrada anteriormente."
                    )
                else:
                    raise DatabaseError(
                        f"Erro de integridade: {e}",
                        "❌ Erro ao salvar NFe no banco. Verifique os dados e tente novamente."
                    )
            
            except SQLAlchemyError as e:
                await self.db.rollback()
                logger.error(f"Erro do SQLAlchemy ao salvar NFe: {e}", exc_info=True)
                raise DatabaseError(
                    f"Erro de banco de dados: {e}",
                    "❌ Erro ao salvar NFe no banco de dados. Tente novamente mais tarde."
                )
            
            return {
                'id': nota_fiscal.id,
                'numero': nota_fiscal.numero,
                'serie': nota_fiscal.serie,
                'chave_acesso': nota_fiscal.chave_acesso,
                'emitente': nota_fiscal.nome_emitente,
                'valor_total': float(nota_fiscal.valor_total),
                'data_emissao': nota_fiscal.data_emissao,
                'total_itens': len(nfe_data.get('itens', [])),
                'total_impostos': len(nfe_data.get('impostos', []))
            }
            
        except (InvalidXMLError, ValidationError, DatabaseError):
            # Erros já tratados, apenas repassar
            if self.db:
                await self.db.rollback()
            raise
            
        except Exception as e:
            if self.db:
                await self.db.rollback()
            
            logger.error(f"Erro inesperado ao processar XML: {e}", exc_info=True)
            
            # Fornecer mensagem específica baseada no contexto
            if nfe_data:
                msg = f"❌ Erro ao processar NFe {nfe_data.get('numero', 'desconhecida')}. Tente novamente."
            else:
                msg = "❌ Erro ao processar o arquivo XML. Verifique o arquivo e tente novamente."
            
            raise ProcessingError(f"Erro inesperado: {e}", msg)
    
    async def _save_nota_fiscal(
        self, 
        nfe_data: Dict[str, Any], 
        telegram_user_id: int = None
    ) -> NotaFiscal:
        """Salva a nota fiscal no banco"""
        emitente = nfe_data['emitente']
        destinatario = nfe_data.get('destinatario', {}) or {}
        
        nota_fiscal = NotaFiscal(
            numero=nfe_data['numero'],
            serie=nfe_data['serie'],
            chave_acesso=nfe_data['chave_acesso'],
            cnpj_emitente=emitente['cnpj'],
            nome_emitente=emitente['nome'],
            cnpj_destinatario=destinatario.get('cnpj'),
            nome_destinatario=destinatario.get('nome'),
            data_emissao=nfe_data['data_emissao'],
            valor_total=nfe_data['valor_total'],
            arquivo_xml=nfe_data['arquivo_xml'],
            status=StatusNotaEnum.PROCESSADA,
            telegram_user_id=telegram_user_id
        )
        
        self.db.add(nota_fiscal)
        await self.db.flush()  # Para obter o ID
        
        return nota_fiscal
    
    async def _save_itens(self, nota_fiscal_id: int, itens: list):
        """Salva os itens da nota fiscal"""
        for item_data in itens:
            item = ItemNota(
                nota_fiscal_id=nota_fiscal_id,
                numero_item=item_data['numero_item'],
                codigo_produto=item_data.get('codigo_produto'),
                descricao=item_data['descricao'],
                ncm=item_data.get('ncm'),
                cfop=item_data.get('cfop'),
                unidade=item_data.get('unidade'),
                quantidade=item_data['quantidade'],
                valor_unitario=item_data['valor_unitario'],
                valor_total=item_data['valor_total'],
                valor_desconto=item_data.get('valor_desconto', 0)
            )
            self.db.add(item)
    
    async def _save_impostos(self, nota_fiscal_id: int, impostos: list):
        """Salva os impostos da nota fiscal"""
        for imposto_data in impostos:
            # Converter string para enum
            tipo = imposto_data['tipo_imposto']
            if hasattr(TipoImpostoEnum, tipo):
                tipo_enum = getattr(TipoImpostoEnum, tipo)
            else:
                tipo_enum = TipoImpostoEnum.OUTRO
            
            imposto = ImpostoNota(
                nota_fiscal_id=nota_fiscal_id,
                tipo_imposto=tipo_enum,
                base_calculo=imposto_data.get('base_calculo', 0),
                aliquota=imposto_data.get('aliquota', 0),
                valor=imposto_data['valor']
            )
            self.db.add(imposto)
