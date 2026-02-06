"""
Exceções customizadas para o bot
"""


class BotError(Exception):
    """Exceção base para erros do bot"""
    def __init__(self, message: str, user_message: str = None):
        self.message = message
        self.user_message = user_message or message
        super().__init__(self.message)


class InvalidFileError(BotError):
    """Erro de arquivo inválido"""
    pass


class InvalidXMLError(BotError):
    """Erro de XML inválido"""
    pass


class DatabaseError(BotError):
    """Erro de banco de dados"""
    pass


class PDFGenerationError(BotError):
    """Erro na geração de PDF"""
    pass


class ValidationError(BotError):
    """Erro de validação"""
    pass


class ProcessingError(BotError):
    """Erro no processamento"""
    pass
