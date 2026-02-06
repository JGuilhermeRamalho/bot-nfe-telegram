"""
Models SQLAlchemy para as tabelas do banco de dados
"""
from sqlalchemy import (
    Column, BigInteger, Integer, String, DateTime, DECIMAL, 
    Text, Boolean, Enum as SQLEnum, ForeignKey, Index, TIMESTAMP
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from app.database import Base
import enum


# =====================================================
# Enums
# =====================================================

class StatusNotaEnum(str, enum.Enum):
    """Status da nota fiscal"""
    PENDENTE = "pendente"
    PROCESSADA = "processada"
    CANCELADA = "cancelada"
    ERRO = "erro"


class TipoImpostoEnum(str, enum.Enum):
    """Tipos de impostos"""
    ICMS = "ICMS"
    IPI = "IPI"
    PIS = "PIS"
    COFINS = "COFINS"
    ISSQN = "ISSQN"
    II = "II"
    IOF = "IOF"
    CSLL = "CSLL"
    IRPJ = "IRPJ"
    OUTRO = "OUTRO"


class StatusLogEnum(str, enum.Enum):
    """Status de log"""
    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"


# =====================================================
# Models
# =====================================================

class NotaFiscal(Base):
    """Model para tabela notas_fiscais"""
    __tablename__ = "notas_fiscais"
    
    # Primary Key
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    # Dados da nota
    numero = Column(String(20), nullable=False, comment="Número da nota fiscal")
    serie = Column(String(10), nullable=False, comment="Série da nota fiscal")
    chave_acesso = Column(String(44), nullable=False, unique=True, 
                          comment="Chave de acesso de 44 dígitos")
    
    # Dados do emitente
    cnpj_emitente = Column(String(14), nullable=False, 
                          comment="CNPJ do emitente (apenas números)")
    nome_emitente = Column(String(255), nullable=False, 
                          comment="Razão social do emitente")
    
    # Dados do destinatário
    cnpj_destinatario = Column(String(14), nullable=True, 
                              comment="CNPJ do destinatário")
    nome_destinatario = Column(String(255), nullable=True, 
                              comment="Nome do destinatário")
    
    # Dados da nota
    data_emissao = Column(DateTime, nullable=False, 
                         comment="Data de emissão da NFe")
    valor_total = Column(DECIMAL(15, 2), nullable=False, 
                        comment="Valor total da nota fiscal")
    arquivo_xml = Column(Text, nullable=True, 
                        comment="Conteúdo do XML da NFe")
    
    # Status e controle
    status = Column(SQLEnum(StatusNotaEnum, values_callable=lambda x: [e.value for e in x]), 
                   default=StatusNotaEnum.PENDENTE, 
                   comment="Status da nota")
    telegram_user_id = Column(BigInteger, nullable=True, 
                             comment="ID do usuário do Telegram que enviou")
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp(), 
                       comment="Data de criação do registro")
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(),
                       onupdate=func.current_timestamp(),
                       comment="Data da última atualização")
    
    # Relationships
    itens = relationship("ItemNota", back_populates="nota_fiscal", 
                        cascade="all, delete-orphan")
    impostos = relationship("ImpostoNota", back_populates="nota_fiscal", 
                           cascade="all, delete-orphan")
    
    # Índices
    __table_args__ = (
        Index('idx_chave_acesso', 'chave_acesso'),
        Index('idx_cnpj_emitente', 'cnpj_emitente'),
        Index('idx_data_emissao', 'data_emissao'),
        Index('idx_status', 'status'),
        Index('idx_telegram_user', 'telegram_user_id'),
        Index('idx_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<NotaFiscal(id={self.id}, numero={self.numero}, serie={self.serie})>"


class ItemNota(Base):
    """Model para tabela itens_nota"""
    __tablename__ = "itens_nota"
    
    # Primary Key
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    # Foreign Key
    nota_fiscal_id = Column(BigInteger, ForeignKey('notas_fiscais.id', 
                           ondelete='CASCADE', onupdate='CASCADE'),
                           nullable=False, comment="ID da nota fiscal")
    
    # Dados do item
    numero_item = Column(Integer, nullable=False, 
                        comment="Número sequencial do item na nota")
    codigo_produto = Column(String(60), nullable=True, 
                           comment="Código do produto")
    descricao = Column(String(500), nullable=False, 
                      comment="Descrição do produto/serviço")
    ncm = Column(String(8), nullable=True, 
                comment="Nomenclatura Comum do Mercosul")
    cfop = Column(String(4), nullable=True, 
                 comment="Código Fiscal de Operações")
    unidade = Column(String(10), nullable=True, 
                    comment="Unidade de medida (UN, KG, etc)")
    
    # Valores
    quantidade = Column(DECIMAL(15, 4), nullable=False, default=1.0000, 
                       comment="Quantidade")
    valor_unitario = Column(DECIMAL(15, 4), nullable=False, 
                           comment="Valor unitário")
    valor_total = Column(DECIMAL(15, 2), nullable=False, 
                        comment="Valor total do item")
    valor_desconto = Column(DECIMAL(15, 2), default=0.00, 
                           comment="Valor de desconto")
    
    # Timestamp
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    
    # Relationships
    nota_fiscal = relationship("NotaFiscal", back_populates="itens")
    impostos = relationship("ImpostoNota", back_populates="item", 
                           cascade="all, delete-orphan")
    
    # Índices
    __table_args__ = (
        Index('idx_nota_fiscal', 'nota_fiscal_id'),
        Index('idx_codigo_produto', 'codigo_produto'),
    )
    
    def __repr__(self):
        return f"<ItemNota(id={self.id}, descricao={self.descricao[:30]})>"


class ImpostoNota(Base):
    """Model para tabela impostos_nota"""
    __tablename__ = "impostos_nota"
    
    # Primary Key
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    # Foreign Keys
    nota_fiscal_id = Column(BigInteger, ForeignKey('notas_fiscais.id',
                           ondelete='CASCADE', onupdate='CASCADE'),
                           nullable=False, comment="ID da nota fiscal")
    item_nota_id = Column(BigInteger, ForeignKey('itens_nota.id',
                         ondelete='CASCADE', onupdate='CASCADE'),
                         nullable=True, 
                         comment="ID do item (NULL se for imposto geral)")
    
    # Dados do imposto
    tipo_imposto = Column(SQLEnum(TipoImpostoEnum, values_callable=lambda x: [e.value for e in x]), 
                         nullable=False, 
                         comment="Tipo de imposto")
    descricao_imposto = Column(String(100), nullable=True, 
                              comment="Descrição adicional do imposto")
    
    # Valores
    base_calculo = Column(DECIMAL(15, 2), default=0.00, 
                         comment="Base de cálculo")
    aliquota = Column(DECIMAL(5, 2), default=0.00, 
                     comment="Alíquota em percentual")
    valor = Column(DECIMAL(15, 2), nullable=False, 
                  comment="Valor do imposto")
    
    # Timestamp
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    
    # Relationships
    nota_fiscal = relationship("NotaFiscal", back_populates="impostos")
    item = relationship("ItemNota", back_populates="impostos")
    
    # Índices
    __table_args__ = (
        Index('idx_nota_fiscal', 'nota_fiscal_id'),
        Index('idx_item_nota', 'item_nota_id'),
        Index('idx_tipo_imposto', 'tipo_imposto'),
    )
    
    def __repr__(self):
        return f"<ImpostoNota(id={self.id}, tipo={self.tipo_imposto}, valor={self.valor})>"


class UsuarioTelegram(Base):
    """Model para tabela usuarios_telegram"""
    __tablename__ = "usuarios_telegram"
    
    # Primary Key
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    # Dados do usuário
    telegram_id = Column(BigInteger, nullable=False, unique=True, 
                        comment="ID único do usuário no Telegram")
    username = Column(String(255), nullable=True, 
                     comment="Username do Telegram")
    first_name = Column(String(255), nullable=False, 
                       comment="Primeiro nome")
    last_name = Column(String(255), nullable=True, 
                      comment="Sobrenome")
    is_active = Column(Boolean, default=True, 
                      comment="Se o usuário está ativo")
    is_admin = Column(Boolean, default=False, 
                     comment="Se o usuário é administrador")
    
    # Timestamps
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(),
                       onupdate=func.current_timestamp())
    last_interaction = Column(TIMESTAMP, nullable=True, 
                             comment="Última interação com o bot")
    
    # Índices
    __table_args__ = (
        Index('idx_telegram_id', 'telegram_id'),
        Index('idx_username', 'username'),
        Index('idx_is_active', 'is_active'),
    )
    
    def __repr__(self):
        return f"<UsuarioTelegram(id={self.id}, telegram_id={self.telegram_id})>"


class LogBot(Base):
    """Model para tabela logs_bot"""
    __tablename__ = "logs_bot"
    
    # Primary Key
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    # Dados do log
    telegram_user_id = Column(BigInteger, nullable=True, 
                             comment="ID do usuário do Telegram")
    action = Column(String(100), nullable=False, 
                   comment="Ação realizada")
    details = Column(Text, nullable=True, 
                    comment="Detalhes da ação em JSON")
    status = Column(SQLEnum(StatusLogEnum, values_callable=lambda x: [e.value for e in x]), 
                   default=StatusLogEnum.SUCCESS)
    error_message = Column(Text, nullable=True, 
                          comment="Mensagem de erro se houver")
    
    # Timestamp
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    
    # Índices
    __table_args__ = (
        Index('idx_telegram_user', 'telegram_user_id'),
        Index('idx_action', 'action'),
        Index('idx_status', 'status'),
        Index('idx_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<LogBot(id={self.id}, action={self.action}, status={self.status})>"
