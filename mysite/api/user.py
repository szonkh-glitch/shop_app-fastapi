from fastapi import HTTPException, Depends, APIRouter
from mysite.database.models import UserProfile
from mysite.database.schema import UserProfileOutSchema
from mysite.database.db import sessional
from sqlalchemy.orm import Session
from typing import List


user_router = APIRouter(prefix="/user")


async def get_db():
    db = sessional()
    try:
        yield db
    finally:
        db.close()


@user_router.get('/{user_id}', response_model=UserProfileOutSchema)
async def detail_user(user_id: int, db: Session = Depends(get_db)):
    user =  db.query(UserProfile).filter(UserProfile.id==user_id).first()
    if not user:
        raise HTTPException(detail="User not found", status_code=400)
    return user