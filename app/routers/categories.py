from fastapi import  APIRouter, Query, HTTPException
from pathlib import Path
import json

router = APIRouter(prefix="/categories", tags=["Categories"])


from app.schemas.categorySchema import  CategoryRead, CategoryPage

BASE_DIR = Path(__file__).resolve().parent
POSTS_FILE = "app/data/categories.json"

with open(POSTS_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

categories = data["categories"]


# find category by ID
def find_category_by_id(category_id: int):
    return next(
        (category for category in categories if category["id"] == category_id),
        None
    )


#save categories to json file
def save_categories_to_file():
    with open(POSTS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            {"categories": categories},
            file,
            ensure_ascii=False,
            indent=4
        )


# get category by ID
@router.get("/{category_id}", response_model=CategoryRead)
def get_category(category_id: int):
    category = find_category_by_id(category_id)

    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")

    return category


# get all categories with filters and pagination
@router.get("/", response_model=CategoryPage)
def list_categories():

    return ({ 
        "categories": categories})
    




