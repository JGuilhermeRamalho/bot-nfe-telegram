"""
Modelos de dados para NFe
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class NFeBase(BaseModel):
    """Schema base para NFe"""
    numero: str = Field(..., description="Número da NFe")
    serie: str = Field(..., description="Série da NFe")
    chave_acesso: str = Field(..., description="Chave de acesso da NFe")
    data_emissao: datetime = Field(default_factory=datetime.now, description="Data de emissão")
    valor_total: float = Field(..., gt=0, description="Valor total da NFe")
    cnpj_emitente: str = Field(..., description="CNPJ do emitente")
    nome_emitente: str = Field(..., description="Nome do emitente")
    cnpj_destinatario: Optional[str] = Field(None, description="CNPJ do destinatário")
    nome_destinatario: Optional[str] = Field(None, description="Nome do destinatário")


class NFeCreate(NFeBase):
    """Schema para criação de NFe"""
    pass


class NFeResponse(NFeBase):
    """Schema para resposta de NFe"""
    id: int = Field(..., description="ID da NFe no banco")
    
    class Config:
        from_attributes = True


class NFeUpdate(BaseModel):
    """Schema para atualização de NFe"""
    numero: Optional[str] = None
    serie: Optional[str] = None
    chave_acesso: Optional[str] = None
    valor_total: Optional[float] = None
    cnpj_destinatario: Optional[str] = None
    nome_destinatario: Optional[str] = None
