# Posts API

FastAPI and SQLAlchemy API backed by PostgreSQL. On first startup, the records in
`app/data/` are inserted if the authors, categories, and posts tables are all
empty. Existing data is left untouched.

## Run locally

Create a `.env` file in the project root:

```dotenv
POSTGRES_USER=posts
POSTGRES_PASSWORD=change-me
POSTGRES_DB=posts
DATABASE_URL=postgresql+psycopg://posts:change-me@localhost:5433/posts
```

Start PostgreSQL and the API:

```sh
docker compose up -d db
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`; interactive documentation is
at `/docs`.

## Routes

- `GET /api/authors/`, `GET /api/authors/{author_id}`
- `POST /api/authors/`, `PATCH /api/authors/{author_id}`,
  `DELETE /api/authors/{author_id}`
- `GET /api/categories/`, `GET /api/categories/{category_id}`
- `POST /api/categories/`, `PATCH /api/categories/{category_id}`,
  `DELETE /api/categories/{category_id}`
- `GET /api/posts/`, `GET /api/posts/{post_id}`
- `POST /api/posts/`, `PATCH /api/posts/{post_id}`,
  `DELETE /api/posts/{post_id}`

Post listing supports `q`, `category`, `author_id`, `page`, and `page_size`
query parameters. Create and update bodies are validated, including checking
that referenced authors and categories exist. Deleting an author or category
that is still referenced by posts returns `409 Conflict`.
