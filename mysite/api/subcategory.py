from mysite.database.models import SubCategory
from mysite.database.schema import SubcategoryInputSchema, SubcategoryOutSchema
from mysite.database.db import sessional
from sqlalchemy.orm import Session
from fastapi import APIRouter, HTTPException, Depends
from typing import List

subcategory_router = APIRouter(prefix="/subcategory", tags=["subcategory CRUD"])

async def get_db():
    db = sessional()
    try:
        yield db
    finally:
        db.close()

@subcategory_router.post('/', response_model=SubcategoryOutSchema)
async def create_subcategory(subcategory: SubcategoryInputSchema, db: Session = Depends(get_db)):
    subcategory_db = SubCategory(**subcategory.dict())
    db.add(subcategory_db)
    db.commit()
    db.refresh(subcategory_db)
    return subcategory_db

@subcategory_router.get('/', response_model=List[SubcategoryOutSchema])
async def list_subcategory(db: Session = Depends(get_db)):
    return db.query(SubCategory).all()

@subcategory_router.get('/{subcategory_id}', response_model=SubcategoryOutSchema)
async def detail_subcategory(subcategory_id: int, db: Session = Depends(get_db)):
    subcategory = db.query(SubCategory).filter(SubCategory.id == subcategory_id).first()
    if not subcategory:
        raise HTTPException(status_code=404, detail="SubCategory not found")
    return subcategory

@subcategory_router.put('/{subcategory_id}', response_model=dict)
async def update_subcategory(subcategory_id: int, subcategory: SubcategoryInputSchema,
                          db: Session = Depends(get_db)):
    subcategory_db = db.query(SubCategory).filter(SubCategory.id == subcategory_id).first()
    if not subcategory_db:
        raise HTTPException(status_code=404, detail="Category not found")
    for subcategory_key, subcategory_value in subcategory.dict().items():
        setattr(subcategory_db, subcategory_key, subcategory_value)

    db.commit()
    db.refresh(subcategory_db)
    return {'message': 'SubCategory updated'}

@subcategory_router.delete('/{subcategory_id}', response_model=dict)
async def delete_subcategory(subcategory_id: int, db: Session = Depends(get_db)):
    subcategory_db = db.query(SubCategory).filter(SubCategory.id == subcategory_id).first()
    if not subcategory_db:
        raise HTTPException(status_code=404, detail="SubCategory not found")

    db.delete(subcategory_db)
    db.commit()
    return {'message': 'SubCategory deleted'}