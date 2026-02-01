"""
Entity Relations API Endpoints
"""

from typing import Optional, List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, TokenPayload
from app.schemas.relation import EntityRelationCreate, EntityRelationResponse
from app.services.relation_service import relation_service

router = APIRouter()


@router.post("", response_model=EntityRelationResponse)
async def create_relation(
    relation_in: EntityRelationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Create a new entity relation
    """
    # Check if relation already exists
    existing = await relation_service.find_relation(
        db,
        relation_in.from_id,
        relation_in.from_type,
        relation_in.to_id,
        relation_in.to_type,
        relation_in.relation_type,
        relation_in.relation_type_group
    )
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Relation already exists"
        )
    
    relation = await relation_service.create_relation(db, relation_in)
    return EntityRelationResponse.model_validate(relation)


@router.delete("")
async def delete_relation(
    from_id: UUID = Query(...),
    from_type: str = Query(...),
    to_id: UUID = Query(...),
    to_type: str = Query(...),
    relation_type: str = Query(...),
    relation_type_group: str = Query(default="COMMON"),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Delete entity relation
    """
    deleted = await relation_service.delete_relation(
        db, from_id, from_type, to_id, to_type, relation_type, relation_type_group
    )
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Relation not found"
        )
    
    return {"message": "Relation deleted successfully"}


@router.get("/from", response_model=List[EntityRelationResponse])
async def get_relations_from_entity(
    from_id: UUID = Query(...),
    from_type: str = Query(...),
    relation_type: Optional[str] = Query(None),
    relation_type_group: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get all relations from an entity
    """
    relations = await relation_service.get_relations_from(
        db, from_id, from_type, relation_type, relation_type_group
    )
    return [EntityRelationResponse.model_validate(r) for r in relations]


@router.get("/to", response_model=List[EntityRelationResponse])
async def get_relations_to_entity(
    to_id: UUID = Query(...),
    to_type: str = Query(...),
    relation_type: Optional[str] = Query(None),
    relation_type_group: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Get all relations to an entity
    """
    relations = await relation_service.get_relations_to(
        db, to_id, to_type, relation_type, relation_type_group
    )
    return [EntityRelationResponse.model_validate(r) for r in relations]


@router.get("/info", response_model=Optional[EntityRelationResponse])
async def find_relation(
    from_id: UUID = Query(...),
    from_type: str = Query(...),
    to_id: UUID = Query(...),
    to_type: str = Query(...),
    relation_type: str = Query(...),
    relation_type_group: str = Query(default="COMMON"),
    db: AsyncSession = Depends(get_db),
    current_user: TokenPayload = Depends(get_current_user)
):
    """
    Find specific relation
    """
    relation = await relation_service.find_relation(
        db, from_id, from_type, to_id, to_type, relation_type, relation_type_group
    )
    
    if not relation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Relation not found"
        )
    
    return EntityRelationResponse.model_validate(relation)
