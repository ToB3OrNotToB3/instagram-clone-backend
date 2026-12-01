# FastAPI Instagram backend clone 

## Approach:

I'm learning backend development by watching a backend fundamentals
playlist and building each concept into this project as I go, instead of
watching everything first and building later.

- **Backend only.** There's no frontend. I test the API through FastAPI's
  `/docs` page so I can focus on how the backend works.
- **Raw SQL before an ORM.** I'm writing SQL directly with psycopg so I
  understand what's actually sent to the database. I plan to move to
  SQLAlchemy once Im comfortable with this.
- **Rules live in the database.** Things like lowercase-only usernames,
  case-insensitive unique emails and deleting a users posts when the user
  is deleted are enforced by PostgreSQL constraints not just Python code
  so no part of the app can skip them.

## Progress:
- [x] PostgreSQL schema: users, posts
- [x] GET /users/{id}, with 404 for missing users
- [x] Database credentials in environment variables
- [ ] POST /users saves to the database
- [ ] Authentication
- [ ] Likes, comments, shares

## Running locally
1. Create and activate a virtual environment
2. `pip install -r requirements.txt`
3. Create a `.env` file (see `.env.example`)
4. Create the tables using `schema.sql`
5. `uvicorn main:app --reload`, then open http://127.0.0.1:8000/docs
  
