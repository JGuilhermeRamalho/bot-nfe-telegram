"""
Modelos de dados para usuários do Telegram
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Schema base para usuário"""
    telegram_id: int = Field(..., description="ID do usuário no Telegram")
    username: Optional[str] = Field(None, description="Username do Telegram")
    first_name: str = Field(..., description="Primeiro nome")
    last_name: Optional[str] = Field(None, description="Sobrenome")
    is_active: bool = Field(default=True, description="Se o usuário está ativo")


class UserCreate(UserBase):
    """Schema para criação de usuário"""
    pass


class UserResponse(UserBase):
    """Schema para resposta de usuário"""
    id: int = Field(..., description="ID do usuário no banco")
    created_at: datetime = Field(default_factory=datetime.now, description="Data de criação")
    updated_at: datetime = Field(default_factory=datetime.now, description="Data de atualização")
    
    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """Schema para atualização de usuário"""
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    is_active: Optional[bool] = None
