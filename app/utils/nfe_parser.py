"""
Parser de XML de NFe (Nota Fiscal Eletrônica)
"""
import xmltodict
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
from app.utils.exceptions import InvalidXMLError, ValidationError

logger = logging.getLogger(__name__)


class NFeXMLParser:
    """
    Classe para fazer parse de arquivos XML de NFe (Nota Fiscal Eletrônica)
    
    Esta classe é responsável por:
    - Validar o formato XML
    - Extrair dados estruturados da NFe
    - Processar informações do emitente, destinatário, itens e impostos
    - Converter valores e datas para os tipos corretos
    
    Suporta tanto NFes autorizadas (com nfeProc) quanto não autorizadas (apenas NFe)
    """
    
    def __init__(self):
        """
        Inicializa o parser
        
        Attributes:
            xml_dict: Dicionário com XML parseado
            nfe_data: Dados estruturados extraídos da NFe
        """
        self.xml_dict = None
        self.nfe_data = None
    
    def parse(self, xml_content: str) -> Dict[str, Any]:
        """
        Faz parse do XML da NFe e extrai as informações principais
        
        Args:
            xml_content: Conteúdo do arquivo XML
            
        Returns:
            Dicionário com os dados da NFe
            
        Raises:
            InvalidXMLError: Se o XML for inválido ou não for uma NFe
            ValidationError: Se os dados da NFe forem inválidos
        """
        try:
            # Validar conteúdo
            if not xml_content or not xml_content.strip():
                raise InvalidXMLError(
                    "Arquivo XML vazio",
                    "❌ O arquivo XML está vazio. Por favor, envie um arquivo válido."
                )
            
            # Verificar se é XML
            if not xml_content.strip().startswith('<?xml') and not xml_content.strip().startswith('<'):
                raise InvalidXMLError(
                    "Conteúdo não é XML",
                    "❌ O arquivo não parece ser um XML válido. Verifique o formato do arquivo."
                )
            
            # Parse XML
            try:
                self.xml_dict = xmltodict.parse(xml_content)
            except Exception as e:
                logger.error(f"Erro ao fazer parse XML: {e}", exc_info=True)
                raise InvalidXMLError(
                    f"Erro ao fazer parse do XML: {e}",
                    "❌ Erro ao ler o arquivo XML. O arquivo pode estar corrompido ou malformado."
                )
            
            # Verificar se é uma NFe válida
            if 'nfeProc' in self.xml_dict:
                # XML com protocolo de autorização
                try:
                    self.nfe_data = self.xml_dict['nfeProc']['NFe']['infNFe']
                except (KeyError, TypeError) as e:
                    raise InvalidXMLError(
                        f"Estrutura NFe inválida: {e}",
                        "❌ Estrutura da NFe inválida. Verifique se o arquivo está completo."
                    )
            elif 'NFe' in self.xml_dict:
                # XML sem protocolo (não autorizado)
                try:
                    self.nfe_data = self.xml_dict['NFe']['infNFe']
                except (KeyError, TypeError) as e:
                    raise InvalidXMLError(
                        f"Estrutura NFe inválida: {e}",
                        "❌ Estrutura da NFe inválida. Verifique se o arquivo está completo."
                    )
            else:
                raise InvalidXMLError(
                    "XML não contém estrutura de NFe",
                    "❌ Este arquivo não é uma NFe válida. Envie apenas arquivos XML de Nota Fiscal Eletrônica."
                )
            
            # Extrair dados com validação
            try:
                return {
                    'chave_acesso': self._extract_chave_acesso(),
                    'numero': self._extract_numero(),
                    'serie': self._extract_serie(),
                    'data_emissao': self._extract_data_emissao(),
                    'emitente': self._extract_emitente(),
                    'destinatario': self._extract_destinatario(),
                    'valor_total': self._extract_valor_total(),
                    'itens': self._extract_itens(),
                    'impostos': self._extract_impostos(),
                    'arquivo_xml': xml_content
                }
            except (InvalidXMLError, ValidationError):
                raise
            except Exception as e:
                logger.error(f"Erro ao extrair dados da NFe: {e}", exc_info=True)
                raise ValidationError(
                    f"Erro ao extrair dados: {e}",
                    f"❌ Erro ao processar dados da NFe: {str(e)}"
                )
            
        except (InvalidXMLError, ValidationError):
            raise
        except Exception as e:
            logger.error(f"Erro inesperado ao processar XML: {e}", exc_info=True)
            raise InvalidXMLError(
                f"Erro inesperado: {e}",
                "❌ Erro inesperado ao processar o arquivo. Tente novamente ou contate o suporte."
            )
    
    def _extract_chave_acesso(self) -> str:
        """
        Extrai a chave de acesso da NFe
        
        A chave de acesso é um código numérico de 44 dígitos que identifica
        unicamente cada NFe emitida no Brasil.
        
        Returns:
            String com 44 dígitos da chave de acesso
            
        Raises:
            ValidationError: Se chave não tiver 44 dígitos ou não for encontrada
        """
        try:
            chave = self.nfe_data.get('@Id', '').replace('NFe', '')
            if not chave or len(chave) != 44:
                raise ValueError("Chave de acesso inválida")
            return chave
        except Exception as e:
            raise ValueError(f"Erro ao extrair chave de acesso: {e}")
    
    def _extract_numero(self) -> str:
        """
        Extrai o número da NFe
        
        O número é sequencial e identifica a nota dentro da série.
        
        Returns:
            String com o número da nota
            
        Raises:
            ValueError: Se número não for encontrado no XML
        """
        try:
            ide = self.nfe_data.get('ide', {})
            numero = ide.get('nNF', '')
            if not numero:
                raise ValueError("Número da NFe não encontrado")
            return str(numero)
        except Exception as e:
            raise ValueError(f"Erro ao extrair número: {e}")
    
    def _extract_serie(self) -> str:
        """
        Extrai a série da NFe
        
        A série agrupa notas fiscais e geralmente é '1' para empresas pequenas.
        
        Returns:
            String com a série (padrão '1' se não especificada)
            
        Raises:
            ValueError: Em caso de erro na extração
        """
        try:
            ide = self.nfe_data.get('ide', {})
            serie = ide.get('serie', '1')
            return str(serie)
        except Exception as e:
            raise ValueError(f"Erro ao extrair série: {e}")
    
    def _extract_data_emissao(self) -> datetime:
        """
        Extrai a data de emissão da NFe
        
        Tenta múltiplos formatos de data:
        - ISO 8601 com timezone (dhEmi): 2024-01-27T14:30:00-03:00
        - ISO 8601 sem timezone: 2024-01-27T14:30:00
        - Data simples (dEmi): 2024-01-27
        
        Returns:
            Objeto datetime com a data de emissão
            
        Raises:
            ValueError: Se data não for encontrada ou formato inválido
        """
        try:
            ide = self.nfe_data.get('ide', {})
            data_str = ide.get('dhEmi') or ide.get('dEmi')
            
            if not data_str:
                raise ValueError("Data de emissão não encontrada")
            
            # Tentar diferentes formatos
            for fmt in ['%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%d', '%Y-%m-%dT%H:%M:%S']:
                try:
                    # Remove timezone se presente
                    data_clean = data_str.split('-03:00')[0].split('+')[0].split('Z')[0]
                    return datetime.strptime(data_clean, fmt.replace('%z', ''))
                except ValueError:
                    continue
            
            raise ValueError(f"Formato de data não reconhecido: {data_str}")
            
        except Exception as e:
            raise ValueError(f"Erro ao extrair data de emissão: {e}")
    
    def _extract_emitente(self) -> Dict[str, str]:
        """Extrai dados do emitente"""
        try:
            emit = self.nfe_data.get('emit', {})
            
            cnpj = emit.get('CNPJ', '')
            if not cnpj:
                raise ValueError("CNPJ do emitente não encontrado")
            
            nome = emit.get('xNome') or emit.get('xFant', '')
            if not nome:
                raise ValueError("Nome do emitente não encontrado")
            
            return {
                'cnpj': cnpj,
                'nome': nome
            }
        except Exception as e:
            raise ValueError(f"Erro ao extrair emitente: {e}")
    
    def _extract_destinatario(self) -> Optional[Dict[str, str]]:
        """Extrai dados do destinatário"""
        try:
            dest = self.nfe_data.get('dest', {})
            
            if not dest:
                return None
            
            cnpj = dest.get('CNPJ') or dest.get('CPF', '')
            nome = dest.get('xNome', '')
            
            if cnpj or nome:
                return {
                    'cnpj': cnpj,
                    'nome': nome
                }
            
            return None
        except Exception as e:
            logger.warning(f"Erro ao extrair destinatário: {e}")
            return None
    
    def _extract_valor_total(self) -> float:
        """Extrai o valor total da NFe"""
        try:
            total = self.nfe_data.get('total', {})
            icms_tot = total.get('ICMSTot', {})
            valor_nf = icms_tot.get('vNF', '0')
            
            return float(valor_nf)
        except Exception as e:
            raise ValueError(f"Erro ao extrair valor total: {e}")
    
    def _extract_itens(self) -> List[Dict[str, Any]]:
        """Extrai os itens da NFe"""
        try:
            det = self.nfe_data.get('det', [])
            
            # Se for um único item, transformar em lista
            if isinstance(det, dict):
                det = [det]
            
            itens = []
            for idx, item in enumerate(det, 1):
                prod = item.get('prod', {})
                
                item_data = {
                    'numero_item': idx,
                    'codigo_produto': prod.get('cProd', ''),
                    'descricao': prod.get('xProd', ''),
                    'ncm': prod.get('NCM', ''),
                    'cfop': prod.get('CFOP', ''),
                    'unidade': prod.get('uCom', ''),
                    'quantidade': float(prod.get('qCom', 0)),
                    'valor_unitario': float(prod.get('vUnCom', 0)),
                    'valor_total': float(prod.get('vProd', 0)),
                    'valor_desconto': float(prod.get('vDesc', 0))
                }
                
                itens.append(item_data)
            
            return itens
            
        except Exception as e:
            logger.error(f"Erro ao extrair itens: {e}")
            return []
    
    def _extract_impostos(self) -> List[Dict[str, Any]]:
        """Extrai os impostos da NFe"""
        impostos = []
        
        try:
            # Impostos totais
            total = self.nfe_data.get('total', {})
            icms_tot = total.get('ICMSTot', {})
            
            # ICMS
            v_icms = float(icms_tot.get('vICMS', 0))
            if v_icms > 0:
                impostos.append({
                    'tipo_imposto': 'ICMS',
                    'valor': v_icms,
                    'base_calculo': float(icms_tot.get('vBC', 0)),
                    'aliquota': 0.0
                })
            
            # IPI
            v_ipi = float(icms_tot.get('vIPI', 0))
            if v_ipi > 0:
                impostos.append({
                    'tipo_imposto': 'IPI',
                    'valor': v_ipi,
                    'base_calculo': 0.0,
                    'aliquota': 0.0
                })
            
            # PIS
            v_pis = float(icms_tot.get('vPIS', 0))
            if v_pis > 0:
                impostos.append({
                    'tipo_imposto': 'PIS',
                    'valor': v_pis,
                    'base_calculo': 0.0,
                    'aliquota': 0.0
                })
            
            # COFINS
            v_cofins = float(icms_tot.get('vCOFINS', 0))
            if v_cofins > 0:
                impostos.append({
                    'tipo_imposto': 'COFINS',
                    'valor': v_cofins,
                    'base_calculo': 0.0,
                    'aliquota': 0.0
                })
            
            return impostos
            
        except Exception as e:
            logger.error(f"Erro ao extrair impostos: {e}")
            return []
    
    def validate(self, xml_content: str) -> bool:
        """
        Valida se o XML é uma NFe válida
        
        Args:
            xml_content: Conteúdo do arquivo XML
            
        Returns:
            True se for válida, False caso contrário
        """
        try:
            xml_dict = xmltodict.parse(xml_content)
            return 'nfeProc' in xml_dict or 'NFe' in xml_dict
        except Exception:
            return False
