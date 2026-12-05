from datetime import datetime 
from fastapi import FastAPI
from pydantic import BaseModel,StringConstraints,field_validator
import psycopg 
from fastapi import HTTPException, Depends 
from dotenv import load_dotenv
import os 
from typing import Annotated, Literal 

load_dotenv()
DB_PASSWORD = os.environ["DB_PASSWORD"]
DB_PORT = os.environ["DB_PORT"]
DB_NAME = os.environ["DB_NAME"]
DB_USER =  os.environ["DB_USER"]
DB_HOST = os.environ["DB_HOST"]
def get_connection():
    connection = psycopg.connect(
            host= DB_HOST,
            port= DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD)
    return connection 
def get_db():
    with get_connection() as conn:
        yield conn

class UserCreate(BaseModel):
    username: Annotated[str, StringConstraints(max_length = 30)]
    email: str
    password: str
    @field_validator("username")
    @classmethod
    def username_lowercase(cls, value):
        if value != value.lower():
            raise ValueError("Username cant have caps")
        return value 

class UserResponse(BaseModel):
    id: int
    username : str
    email: str

class PostCreate(BaseModel):
    posted_by: int 
    post_type: Literal["feed", "reel"]
    media_url: str 
    caption: Annotated[str, StringConstraints(max_length = 300)] | None = None 

class PostResponse(BaseModel):
    id: int 
    posted_at: datetime
    posted_by : int
    post_type: Literal["feed", "reel"]
    media_url : str
    caption: str | None


app = FastAPI()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/users", status_code = 201, response_model = UserResponse)
def create_user(user: UserCreate, conn = Depends(get_db)):
   
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO users(username, email, password_hash) VALUES(%s,%s,%s) RETURNING id, username, email",(user.username, user.email, "not_hashed_yet"))
            row = cur.fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code = 409, detail = "Username or email already exists")
    return {"username": row[1], "id": row[0], "email": row[2]}

@app.get("/users/{user_id}", response_model = UserResponse)
def get_user(user_id: int, conn = Depends(get_db)):
    
    with conn.cursor() as cur:
        cur.execute("SELECT id, username, email FROM users WHERE id = %s;",(user_id,))
        row = cur.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="User not found")

    return{
    "id": row[0],
    "username": row[1],
    "email": row[2] 
    }


@app.post("/posts", status_code = 201, response_model = PostResponse)
def create_post(post : PostCreate, conn = Depends(get_db)):
    try:
        with conn.cursor() as curr:
            curr.execute("INSERT INTO posts(posted_by, post_type, media_url, caption) VALUES(%s,%s,%s,%s) RETURNING id, posted_at, posted_by, post_type, media_url, caption",(post.posted_by, post.post_type, post.media_url, post.caption))
            row = curr.fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=422, detail="the user you referenced doesn't exist")
    return {"id": row[0], "posted_at": row[1], "posted_by" : row[2], "post_type": row[3], "media_url": row[4], "caption": row[5]}
    

    

        

