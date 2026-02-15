from mysite.database.models import Product
from mysite.database.schema import ProductInputSchema, ProductOutSchema
from mysite.database.db import sessional
from sqlalchemy.orm import Session
from fastapi import APIRouter, HTTPException, Depends
from typing import List

product_router = APIRouter(prefix="/product", tags=["product CRUD"])

async def get_db():
    db = sessional()
    try:
        yield db
    finally:
        db.close()

@product_router.post('/', response_model=ProductOutSchema)
async def create_product(product: ProductInputSchema, db: Session = Depends(get_db)):
    product_db = Product(**product.dict())
    db.add(product_db)
    db.commit()
    db.refresh(product_db)
    return product_db

@product_router.get('/', response_model=List[ProductOutSchema])
async def list_product(db: Session = Depends(get_db)):
    return db.query(Product).all()

@product_router.get('/{product_id}', response_model=ProductOutSchema)
async def detail_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="SubCategory not found")
    return product

@product_router.put('/{product_id}', response_model=dict)
async def update_product(product_id: int, product: ProductInputSchema,
                          db: Session = Depends(get_db)):
    product_db = db.query(Product).filter(Product.id == product_id).first()
    if not product_db:
        raise HTTPException(status_code=404, detail="Product_db not found")
    for product_db_key, product_db_value in product_db.dict().items():
        setattr(product_db, product_db_key, product_db_value)

    db.commit()
    db.refresh(product_db)
    return {'message': 'Product updated'}

@product_router.delete('/{product_id}', response_model=dict)
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    product_db = db.query(Product).filter(Product.id == product_id).first()
    if not product_db:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product_db)
    db.commit()
    return {'message': 'Product deleted'}