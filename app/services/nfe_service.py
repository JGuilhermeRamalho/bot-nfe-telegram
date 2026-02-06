"""
Serviço para lógica de negócio relacionada a NFe
"""
from typing import List, Optional
from app.repositories.nfe_repository import NFeRepository
from app.models.nfe import NFeCreate, NFeResponse


class NFeService:
    """Serviço para gerenciar operações de NFe"""
    
    def __init__(self):
        self.repository = NFeRepository()
    
    async def create_nfe(self, nfe_data: NFeCreate) -> NFeResponse:
        """
        Cria uma nova NFe
        """
        # Aqui você pode adicionar validações de negócio
        # Por exemplo, validar se o número da NFe já existe
        
        nfe = await self.repository.create(nfe_data)
        return nfe
    
    async def get_nfe_by_id(self, nfe_id: int) -> Optional[NFeResponse]:
        """
        Obtém uma NFe pelo ID
        """
        nfe = await self.repository.get_by_id(nfe_id)
        return nfe
    
    async def list_nfes(self, skip: int = 0, limit: int = 100) -> List[NFeResponse]:
        """
        Lista todas as NFes com paginação
        """
        nfes = await self.repository.list_all(skip=skip, limit=limit)
        return nfes
    
    async def delete_nfe(self, nfe_id: int) -> bool:
        """
        Remove uma NFe
        """
        success = await self.repository.delete(nfe_id)
        return success
    
    async def validate_nfe(self, nfe_data: NFeCreate) -> bool:
        """
        Valida os dados de uma NFe
        """
        # Implementar validações específicas de NFe
        # Por exemplo: validar CNPJ, valores, etc.
        return True
