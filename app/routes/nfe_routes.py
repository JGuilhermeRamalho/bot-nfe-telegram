"""
Rotas para gerenciamento de NFe
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.services.nfe_service import NFeService
from app.models.nfe import NFeCreate, NFeResponse

router = APIRouter()


def get_nfe_service() -> NFeService:
    """Dependency injection para NFeService"""
    return NFeService()


@router.post("/", response_model=NFeResponse)
async def create_nfe(
    nfe_data: NFeCreate,
    service: NFeService = Depends(get_nfe_service)
):
    """
    Cria uma nova NFe
    """
    try:
        nfe = await service.create_nfe(nfe_data)
        return nfe
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{nfe_id}", response_model=NFeResponse)
async def get_nfe(
    nfe_id: int,
    service: NFeService = Depends(get_nfe_service)
):
    """
    Obtém uma NFe pelo ID
    """
    nfe = await service.get_nfe_by_id(nfe_id)
    if not nfe:
        raise HTTPException(status_code=404, detail="NFe não encontrada")
    return nfe


@router.get("/", response_model=List[NFeResponse])
async def list_nfes(
    skip: int = 0,
    limit: int = 100,
    service: NFeService = Depends(get_nfe_service)
):
    """
    Lista todas as NFes
    """
    nfes = await service.list_nfes(skip=skip, limit=limit)
    return nfes


@router.delete("/{nfe_id}")
async def delete_nfe(
    nfe_id: int,
    service: NFeService = Depends(get_nfe_service)
):
    """
    Remove uma NFe
    """
    success = await service.delete_nfe(nfe_id)
    if not success:
        raise HTTPException(status_code=404, detail="NFe não encontrada")
    return {"status": "deleted"}
