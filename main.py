from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Product
from database import SessionLocal,engine
import database_models
from sqlalchemy.orm import Session

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)

database_models.Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "API Working"}  

products =[
    Product(
    id=1,
    name="Phone",
    description="Android smartphone",
    price=25000,
    quantity=10
),

Product(
    id=2,
    name="Headphones",
    description="Wireless headphones",
    price=3500,
    quantity=15
),

Product(
    id=3,
    name="Keyboard",
    description="Mechanical keyboard",
    price=4500,
    quantity=7
),

Product(
    id=4,
    name="Monitor",
    description="27 inch gaming monitor",
    price=18000,
    quantity=3
)
]

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
    
def init_db():
    db = SessionLocal()
    
    count = db.query(database_models.Product).count
    
    if count == 0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
    db.commit()
init_db()        

@app.get("/products")
def getallproducts(db : Session = Depends(get_db)):
    db_products =db.query(database_models.Product).all()
    
    return db_products

@app.get("/product/{id}")
def get_product_by_id(id :int , db : Session = Depends(get_db)):
    db_product =db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        return db_product
    return "Product not found"

@app.post("/products")
def add_product(product : Product,db : Session = Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return product

@app.put("/products/{id}")
def update_product(id: int, product: Product,db : Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.quantity = product.quantity
        db.commit()
        return "Product Updated"
        
    else:
        return "No product found"

@app.delete("/products/{id}")
def delete_product(id: int,db : Session = Depends(get_db)):
    db_product =db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
    else:    
        return "Unable to delete"