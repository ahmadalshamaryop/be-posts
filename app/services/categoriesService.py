from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.model.categoriesModel import Categories
from app.model.postsModel import Posts
from app.schemas.categorySchema import CategoryCreate, CategoryUpdate




def _ensure_name_is_available(
    db: Session,
    name: str,
    exclude_id: int | None = None,
) -> None:
    query = select(Categories.id).where(func.lower(Categories.name) == name.lower())
    if exclude_id is not None:
        query = query.where(Categories.id != exclude_id)
    if db.scalar(query.limit(1)) is not None:
        raise HTTPException(status_code=409, detail="Category name already exists")


def find_category_by_id(db: Session, category_id: int) -> Categories:
    category = db.get(Categories, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


def get_all_categories(db: Session) -> list[Categories]:
    return  list(db.scalars(select(Categories).order_by(Categories.id)).all())



def create_category(db: Session, category_data: CategoryCreate) -> Categories:
    _ensure_name_is_available(db, category_data.name)
    category = Categories(name=category_data.name)  
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


 
def delete_category(db: Session, category_id: int) -> None:
    category = find_category_by_id(db, category_id)
    if db.scalar(select(Posts.id).where(Posts.category == category.name).limit(1)):
        raise HTTPException(
            status_code=409,
            detail="Category cannot be deleted while posts reference it",
        )
    db.delete(category)
    db.commit()
