from fastapi import FastAPI
from pydantic import BaseModel 
import psycopg 
from fastapi import HTTPException
from dotenv import load_dotenv
import os 

load_dotenv()
DB_PASSWORD = os.environ["DB_PASSWORD"]
DB_PORT = os.environ["DB_PORT"]
DB_NAME = os.environ["DB_NAME"]
DB_USER =  os.environ["DB_USER"]
DB_HOST = os.environ["DB_HOST"]

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

app = FastAPI()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/users")
def create_user(user: UserCreate):
    return{"username": user.username}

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

        

