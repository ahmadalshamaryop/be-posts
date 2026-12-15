from fastapi import  APIRouter, Query, HTTPException
from pathlib import Path
import json

router = APIRouter(prefix="/authors", tags=["Authors"])


from app.schemas.authorSchema import  AuthorRead, AuthorPage

BASE_DIR = Path(__file__).resolve().parent
POSTS_FILE = "app/data/authors.json"

with open(POSTS_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

authors = data["authors"]


# find author by ID
def find_author_by_id(author_id: int):
    return next(
        (author for author in authors if author["id"] == author_id),
        None
    )


#save authors to json file
def save_authors_to_file():
    with open(POSTS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            {"authors": authors},
            file,
            ensure_ascii=False,
            indent=4
        )


# get author by ID
@router.get("/{author_id}", response_model=AuthorRead)
def get_author(author_id: int):
    author = find_author_by_id(author_id)

    if author is None:
        raise HTTPException(status_code=404, detail="Author not found")

    return author


# get all authors with filters and pagination
@router.get("/", response_model=AuthorPage)
def list_authors():

    return ({"authors": authors})
    


