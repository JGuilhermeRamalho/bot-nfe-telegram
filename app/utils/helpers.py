"""
Funções auxiliares e utilitárias
"""
import re
from typing import Optional
from datetime import datetime


def validate_cnpj(cnpj: str) -> bool:
    """
    Valida um CNPJ
    """
    # Remove caracteres não numéricos
    cnpj = re.sub(r'[^0-9]', '', cnpj)
    
    # Verifica se tem 14 dígitos
    if len(cnpj) != 14:
        return False
    
    # Verifica se todos os dígitos são iguais
    if cnpj == cnpj[0] * 14:
        return False
    
    # Validação dos dígitos verificadores
    def calculate_digit(cnpj_part: str, weights: list) -> int:
        total = sum(int(digit) * weight for digit, weight in zip(cnpj_part, weights))
        remainder = total % 11
        return 0 if remainder < 2 else 11 - remainder
    
    weights_first = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    weights_second = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    
    first_digit = calculate_digit(cnpj[:12], weights_first)
    second_digit = calculate_digit(cnpj[:13], weights_second)
    
    return cnpj[-2:] == f"{first_digit}{second_digit}"


def format_cnpj(cnpj: str) -> str:
    """
    Formata um CNPJ no padrão XX.XXX.XXX/XXXX-XX
    """
    cnpj = re.sub(r'[^0-9]', '', cnpj)
    if len(cnpj) != 14:
        return cnpj
    return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"


def validate_chave_acesso_nfe(chave: str) -> bool:
    """
    Valida uma chave de acesso de NFe (44 dígitos)
    """
    chave = re.sub(r'[^0-9]', '', chave)
    return len(chave) == 44


def format_currency(value: float) -> str:
    """
    Formata um valor monetário para o padrão brasileiro
    """
    return f"R$ {value:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')


def format_date(date: datetime, format_str: str = "%d/%m/%Y") -> str:
    """
    Formata uma data para string
    """
    return date.strftime(format_str)


def parse_date(date_str: str, format_str: str = "%d/%m/%Y") -> Optional[datetime]:
    """
    Converte uma string em datetime
    """
    try:
        return datetime.strptime(date_str, format_str)
    except ValueError:
        return None
