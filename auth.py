from schema.user import UserBase, UserCreate, UserResponse
from fastapi import APIRouter, HTTPException, status, Depends
from database import Base, engine, get_db
import models
from datetime import timedelta, datetime
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from sqlalchemy.orm import Session, sessionmaker
from models import User
import uuid
from jwt.exceptions import PyJWTError
from pydantic import EmailStr
from schema.token import Token
import os
from dotenv import load_dotenv

load_dotenv()

models.Base.metadata.create_all(bind=engine)

auth_router = APIRouter()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_bearer = OAuth2PasswordBearer(tokenUrl="/token")

@auth_router.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hash_password = bcrypt_context.hash(user.password)
    new_user = User(email=user.email, password=hash_password, id=str(uuid.uuid4()))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@auth_router.post("/token", response_model=Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(UserCreate(email=form_data.username, password=form_data.password), db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
            )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(user.email, user.id, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}

def authenticate_user(user: UserCreate, db: Session = Depends(get_db)):
    details = db.query(User).filter(User.email == user.email).first()
    if not details:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    if not bcrypt_context.verify(user.password, details.password):
        raise HTTPException(status_code=401, detail="Incorrect password")
    return details


def create_access_token(email: EmailStr, user_id: str, expires_delta:timedelta):
    encode = {"email": email, "id": user_id}
    expire = datetime.utcnow() + expires_delta
    encode.update({"exp": expire})
    encoded_jwt = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(token: str = Depends(oauth2_bearer), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        print(payload)
        email: str = payload.get("email")
        user_id: str = payload.get("id")
        print(email, user_id)
        if email is None or user_id is None:
            raise HTTPException( status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials1")
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User no longer exists"
            )
        return user
    except JWTError:
        raise HTTPException( status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials2")
    





