from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.schemas.categorySchema import (
    CategoryCreate,
    CategoryRead,
 )
from app.services.categoriesService import (
    create_category,
    delete_category,
    find_category_by_id,
    get_all_categories,
 )

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("/", response_model=list[CategoryRead])
def read_categories(
    db: Annotated[Session, Depends(get_db)],
) -> list[CategoryRead]:
    return get_all_categories(db)


@router.post("/", response_model=CategoryRead, status_code=201)
def add_category(
    category: CategoryCreate,
    db: Annotated[Session, Depends(get_db)],
) -> CategoryRead:
    return create_category(db, category)


@router.get("/{category_id}", response_model=CategoryRead)
def get_one_category(
    category_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> CategoryRead:
    return find_category_by_id(db, category_id)


 
@router.delete("/{category_id}", status_code=204)
def remove_category(
    category_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    delete_category(db, category_id)
