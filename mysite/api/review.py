from mysite.database.models import Review
from mysite.database.schema import ReviewOutSchema, ReviewInputSchema
from mysite.database.db import sessional
from sqlalchemy.orm import Session
from fastapi import APIRouter, HTTPException, Depends
from typing import List

review_router = APIRouter(prefix="/review", tags=["review CRUD"])

async def get_db():
    db = sessional()
    try:
        yield db
    finally:
        db.close()

@review_router.post('/', response_model=ReviewOutSchema)
async def create_review(review: ReviewInputSchema, db: Session = Depends(get_db)):
    review_db = Review(**review.dict())
    db.add(review_db)
    db.commit()
    db.refresh(review_db)
    return review_db

@review_router.get('/', response_model=List[ReviewOutSchema])
async def list_review(db: Session = Depends(get_db)):
    return db.query(Review).all()

@review_router.get('/{review_id}', response_model=ReviewOutSchema)
async def detail_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review

@review_router.put('/{review_id}', response_model=dict)
async def update_review(review_id: int, product: ReviewInputSchema,
                          db: Session = Depends(get_db)):
    review_db = db.query(Review).filter(Review.id == review_id).first()
    if not review_db:
        raise HTTPException(status_code=404, detail="Review_db not found")
    for review_db_key, review_db_value in review_db.dict().items():
        setattr(review_db, review_db_key, review_db_value)

    db.commit()
    db.refresh(review_db)
    return {'message': 'Review updated'}

@review_router.delete('/{review_id}', response_model=dict)
async def delete_review(review_id: int, db: Session = Depends(get_db)):
    review_db = db.query(Review).filter(Review.id == review_id).first()
    if not review_db:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(review_db)
    db.commit()
    return {'message': 'Review deleted'}