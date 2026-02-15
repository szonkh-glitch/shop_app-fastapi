from mysite.database.models import ProductImage
from mysite.database.schema import ProductImageInputSchema, ProductImageOutSchema
from mysite.database.db import sessional
from sqlalchemy.orm import Session
from fastapi import APIRouter, HTTPException, Depends
from typing import List

product_image_router = APIRouter(prefix="/product_image", tags=["product_image CRUD"])

async def get_db():
    db = sessional()
    try:
        yield db
    finally:
        db.close()

@product_image_router.post('/', response_model=ProductImageOutSchema)
async def create_product_image(product_image: ProductImageInputSchema, db: Session = Depends(get_db)):
    product_image_db = ProductImage(**product_image.dict())
    db.add(product_image_db)
    db.commit()
    db.refresh(product_image_db)
    return product_image_db

@product_image_router.get('/', response_model=List[ProductImageOutSchema])
async def list_product_image(db: Session = Depends(get_db)):
    return db.query(ProductImage).all()

@product_image_router.get('/{product_image_id}', response_model=ProductImageOutSchema)
async def detail_product_image(product_image_id: int, db: Session = Depends(get_db)):
    product_image = db.query(ProductImage).filter(ProductImage.id == product_image_id).first()
    if not product_image:
        raise HTTPException(status_code=404, detail="ProductImage not found")
    return product_image

@product_image_router.put('/{product_image_id}', response_model=dict)
async def update_product_image(product_image_id: int, product_image: ProductImageInputSchema,
                          db: Session = Depends(get_db)):
    product_image_db = db.query(ProductImage).filter(ProductImage.id == product_image_id).first()
    if not product_image_db:
        raise HTTPException(status_code=404, detail="product_image_db not found")
    for product_image_db_key, product_image_db_value in product_image_db.dict().items():
        setattr(product_image_db, product_image_db_key, product_image_db_value)

    db.commit()
    db.refresh(product_image_db)
    return {'message': 'ProductImage updated'}

@product_image_router.delete('/{product_image_id}', response_model=dict)
async def delete_product_image(product_image_id: int, db: Session = Depends(get_db)):
    product_image_db = db.query(ProductImage).filter(ProductImage.id == product_image_id).first()
    if not product_image_db:
        raise HTTPException(status_code=404, detail="product_image not found")

    db.delete(product_image_db)
    db.commit()
    return {'message': 'product_image deleted'}