# Posts API

FastAPI and SQLAlchemy API backed by PostgreSQL. On startup, the categories and
posts in `app/data/` are inserted if they are missing. Posts are assigned to the
first approved admin user; create one before starting the API.

## Run locally

Start PostgreSQL and the API:

```sh
docker compose up -d db
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`; interactive documentation is
at `/docs`.

## Routes

- `POST /api/auth/signup`, `POST /api/auth/login`
- `GET /api/users/me`, `PATCH /api/users/me`
- `GET /api/users/{user_id}`, `GET /api/users/`
- `PATCH /api/users/{user_id}`, `DELETE /api/users/{user_id}`
- `POST /api/users/{user_id}/approve`, `POST /api/users/{user_id}/reject`
- `GET /api/categories/`, `GET /api/categories/{category_id}`
- `POST /api/categories/`, `DELETE /api/categories/{category_id}`
- `GET /api/posts/`, `GET /api/posts/{post_id}`
- `POST /api/posts/`, `PATCH /api/posts/{post_id}`,
  `DELETE /api/posts/{post_id}`

Post listing supports `q`, `category`, `user_id`, `page`, and `page_size`
query parameters. Create and update bodies are validated, including checking
that referenced users and categories exist. Deleting a user or category that
is still referenced by posts returns `409 Conflict`. Category creation and
deletion and administrative user operations require an approved admin account;
users can read and update their own profile.
