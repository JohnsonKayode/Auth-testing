from fastapi import FastAPI, status, HTTPException, Depends
from auth import auth_router
from database import get_db, SessionLocal
from schema.user import UserCreate, UserResponse
from sqlalchemy.orm import Session
from auth import get_current_user
from models import User


app = FastAPI(
    title="Auth Test API",
    description="API for testing authentication",
    version="1.0.0"
)

app.include_router(auth_router)


@app.get("/home")
def home_page():
    return {"message": "Welcome to the Auth Test API!"}


@app.get("/User", response_model=UserResponse)
def get_user(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return current_user


@app.get("/user")
def get_all_users(detail: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    details = db.query(User).all()  # Removed the filter() to get all users
    return details