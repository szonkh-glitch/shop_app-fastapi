from fastapi import APIRouter, Depends, HTTPException
from pyexpat.errors import messages
from mysite.database.db import sessional
from mysite.database.models import UserProfile, Token
from mysite.database.schema import UserProfileOutSchema, UserProfileInputSchema, UserLoginSchema
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from mysite.config import (SECRET_KEY, ALGORITHM, ACCESS_TOKEN_LIFETIME, REFRESH_TOKEN_LIFETIME,)
from datetime import timedelta, datetime, timezone
from jose import jwt

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

auth_router = APIRouter(prefix="/auth", tags=["auth"])
async def get_db():
    db = sessional()
    try:
        yield db
    finally:
        db.close()

def get_password_hash(password):
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_LIFETIME)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict):
    return create_access_token(data, expires_delta=timedelta(minutes=REFRESH_TOKEN_LIFETIME))

@auth_router.post("/register", response_model=dict)
async def register(user: UserProfileInputSchema, db: Session = Depends(get_db)):
    user_db = db.query(UserProfile).filter(UserProfile.username == user.username).first()
    if user_db:
        raise HTTPException(detail="Username already exists", status_code=400)
    email_db = db.query(UserProfile).filter(UserProfile.email == user.email).first()
    if email_db:
        raise HTTPException(detail="Email already exists", status_code=400)

    hash_password = get_password_hash(user.password)
    user_data = UserProfile(
        first_name=user.first_name,
        last_name=user.last_name,
        username=user.username,
        email=user.email,
        age=user.age,
        phone_number=user.phone_number,
        password=hash_password,
        )
    db.add(user_data)
    db.commit()
    db.refresh(user_data)
    return {'messages': 'Registration successful'}

@auth_router.post('/login', response_model=dict)
async def login(user: UserLoginSchema, db: Session = Depends(get_db)):
    user_db = db.query(UserProfile).filter(UserProfile.username == user.username).first()
    if not user_db or not verify_password(user.password, user_db.password):
        raise HTTPException(detail="Information doesn't exist", status_code=401)

    access_token = create_access_token({'sub': user_db.username})
    refresh_token = create_refresh_token({'sub': user_db.username})

    token_db = Token(user_id=user_db.id, token=refresh_token)
    db.add(token_db)
    db.commit()

    return {'access_token': access_token, 'refresh_token': refresh_token, 'token_type': 'Bearer'}

@auth_router.post('/logout')
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(Token).filter(Token.token == refresh_token).first()

    if not stored_token:
        raise HTTPException(detail="Token doesn't exist", status_code=401)

    db.delete(stored_token)
    db.commit()

    return {'messages': 'Logout successful'}

@auth_router.post('/refresh')
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(Token).filter(Token.token == refresh_token).first()
    if not stored_token:
        raise HTTPException(detail="Token doesn't exist", status_code=401)

    access_token = create_access_token({'sub': stored_token.id})
    return {'access_token': access_token, 'token_type': 'bearer'}