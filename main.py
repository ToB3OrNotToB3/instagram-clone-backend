from fastapi import FastAPI
from pydantic import BaseModel,StringConstraints,field_validator
import psycopg 
from fastapi import HTTPException
from dotenv import load_dotenv
import os 
from typing import Annotated


load_dotenv()
DB_PASSWORD = os.environ["DB_PASSWORD"]
DB_PORT = os.environ["DB_PORT"]
DB_NAME = os.environ["DB_NAME"]
DB_USER =  os.environ["DB_USER"]
DB_HOST = os.environ["DB_HOST"]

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

        

app = FastAPI()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/users", status_code = 201)
def create_user(user: UserCreate):
    with psycopg.connect(
            host= DB_HOST,
            port= DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        ) as conn:
            try:
                with conn.cursor() as cur:
                    cur.execute("INSERT INTO users(username, email, password_hash) VALUES(%s,%s,%s) RETURNING id, username, email",(user.username, user.email, "not_hashed_yet"))
                    row = cur.fetchone()
            except psycopg.errors.UniqueViolation or psycopg.errors.CheckViolation:
                raise HTTPException(status_code = 409, detail = "Username already exists")
            

    return {"username": row[1], "id": row[0], "email": row[2]}

@app.get("/users/{user_id}")
def get_user(user_id: int):
    with psycopg.connect(
        host= DB_HOST,
        port= DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    ) as conn:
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




        

