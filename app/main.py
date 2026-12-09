from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import desc
from .database import Base, engine, get_db
from . import models, schemas, services

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Mini ERP Management System", version="1.0.0", description="Products, inventory, customers, suppliers and sales order workflows.")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.on_event("startup")
def startup():
    db = next(get_db())
    try: services.seed(db)
    finally: db.close()

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/health")
def health(): return {"status":"ok"}

@app.get("/api/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    return services.dashboard(db)

@app.get("/api/products", response_model=list[schemas.ProductOut])
def list_products(db: Session = Depends(get_db)):
    return db.query(models.Product).order_by(models.Product.name).all()

@app.post("/api/products", response_model=schemas.ProductOut, status_code=201)
def add_product(data: schemas.ProductCreate, db: Session = Depends(get_db)):
    return services.create_product(db, data)

@app.get("/api/customers", response_model=list[schemas.CustomerOut])
def list_customers(db: Session = Depends(get_db)):
    return db.query(models.Customer).order_by(models.Customer.name).all()

@app.post("/api/customers", response_model=schemas.CustomerOut, status_code=201)
def add_customer(data: schemas.CustomerCreate, db: Session = Depends(get_db)):
    return services.create_customer(db, data)

@app.get("/api/suppliers")
def list_suppliers(db: Session = Depends(get_db)):
    return db.query(models.Supplier).order_by(models.Supplier.name).all()

@app.post("/api/suppliers", status_code=201)
def add_supplier(data: schemas.SupplierCreate, db: Session = Depends(get_db)):
    return services.create_supplier(db, data)

@app.get("/api/orders")
def list_orders(db: Session = Depends(get_db)):
    orders = db.query(models.SalesOrder).order_by(desc(models.SalesOrder.created_at)).all()
    return [{"id":o.id, "customer":o.customer.name, "customer_id":o.customer_id, "status":o.status, "total_amount":o.total_amount, "created_at":o.created_at.isoformat(), "items":[{"product":i.product.name,"product_id":i.product_id,"quantity":i.quantity,"unit_price":i.unit_price} for i in o.items]} for o in orders]

@app.post("/api/orders", status_code=201)
def add_order(data: schemas.OrderCreate, db: Session = Depends(get_db)):
    order = services.create_order(db, data)
    return {"id":order.id, "status":order.status, "total_amount":order.total_amount}

@app.post("/api/orders/{order_id}/complete")
def finish_order(order_id: int, db: Session = Depends(get_db)):
    order = services.complete_order(db, order_id)
    return {"id":order.id, "status":order.status, "total_amount":order.total_amount}

@app.post("/api/orders/{order_id}/cancel")
def stop_order(order_id: int, db: Session = Depends(get_db)):
    order = services.cancel_order(db, order_id)
    return {"id":order.id, "status":order.status}

@app.get("/api/inventory/movements")
def movements(db: Session = Depends(get_db)):
    rows = db.query(models.InventoryMovement).order_by(desc(models.InventoryMovement.created_at)).limit(100).all()
    return [{"id":m.id,"product":m.product.name,"product_id":m.product_id,"type":m.movement_type,"quantity_change":m.quantity_change,"reference":m.reference,"note":m.note,"created_at":m.created_at.isoformat()} for m in rows]

@app.post("/api/seed")
def seed_data(db: Session = Depends(get_db)):
    return services.seed(db)
