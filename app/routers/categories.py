from typing import Annotated
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.auth import  require_admin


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
DB = Annotated[Session, Depends(get_db)]


@router.get("/", response_model=list[CategoryRead])
def read_categories(
    db: DB,
) -> list[CategoryRead]:
    return get_all_categories(db)


@router.post("/", response_model=CategoryRead, status_code=201,dependencies=[Depends(require_admin)])
def add_category(
    category: CategoryCreate,
    db: DB,
) -> CategoryRead:
    return create_category(db, category)


@router.get("/{category_id}", response_model=CategoryRead, dependencies=[Depends(require_admin)])
def get_one_category(
    category_id: int,
    db: DB,
) -> CategoryRead:
    return find_category_by_id(db, category_id)


 
@router.delete("/{category_id}", status_code=204, dependencies=[Depends(require_admin)])
def remove_category(
    category_id: int,
    db: DB,
) -> None:
    delete_category(db, category_id)
