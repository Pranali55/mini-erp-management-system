from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException
from . import models, schemas

def create_product(db: Session, data: schemas.ProductCreate):
    if db.query(models.Product).filter_by(sku=data.sku).first():
        raise HTTPException(409, "SKU already exists")
    product = models.Product(**data.model_dump())
    db.add(product); db.flush()
    if product.stock_qty:
        db.add(models.InventoryMovement(product_id=product.id, movement_type="opening", quantity_change=product.stock_qty, reference="OPENING", note="Opening stock"))
    db.commit(); db.refresh(product)
    return product

def create_customer(db: Session, data: schemas.CustomerCreate):
    if data.email and db.query(models.Customer).filter_by(email=data.email).first():
        raise HTTPException(409, "Customer email already exists")
    obj = models.Customer(**data.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

def create_supplier(db: Session, data: schemas.SupplierCreate):
    obj = models.Supplier(**data.model_dump())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

def create_order(db: Session, data: schemas.OrderCreate):
    customer = db.get(models.Customer, data.customer_id)
    if not customer: raise HTTPException(404, "Customer not found")
    order = models.SalesOrder(customer_id=data.customer_id, notes=data.notes, status="pending")
    total = 0
    for line in data.items:
        product = db.get(models.Product, line.product_id)
        if not product: raise HTTPException(404, f"Product {line.product_id} not found")
        if product.stock_qty < line.quantity:
            raise HTTPException(400, f"Insufficient stock for {product.name}")
        total += product.unit_price * line.quantity
        order.items.append(models.SalesOrderItem(product_id=product.id, quantity=line.quantity, unit_price=product.unit_price))
    order.total_amount = round(total, 2)
    db.add(order); db.commit(); db.refresh(order)
    return order

def complete_order(db: Session, order_id: int):
    order = db.get(models.SalesOrder, order_id)
    if not order: raise HTTPException(404, "Order not found")
    if order.status != "pending": raise HTTPException(409, "Only pending orders can be completed")
    # Validate every line before changing any stock.
    for line in order.items:
        if line.product.stock_qty < line.quantity:
            raise HTTPException(400, f"Insufficient stock for {line.product.name}")
    for line in order.items:
        line.product.stock_qty -= line.quantity
        db.add(models.InventoryMovement(product_id=line.product_id, movement_type="sale", quantity_change=-line.quantity, reference=f"ORDER-{order.id}", note="Sales order completed"))
    order.status = "completed"
    db.commit(); db.refresh(order)
    return order

def cancel_order(db: Session, order_id: int):
    order = db.get(models.SalesOrder, order_id)
    if not order: raise HTTPException(404, "Order not found")
    if order.status == "cancelled": raise HTTPException(409, "Order is already cancelled")
    if order.status == "completed":
        for line in order.items:
            line.product.stock_qty += line.quantity
            db.add(models.InventoryMovement(product_id=line.product_id, movement_type="return", quantity_change=line.quantity, reference=f"ORDER-{order.id}", note="Completed order cancelled; stock restored"))
    order.status = "cancelled"
    db.commit(); db.refresh(order)
    return order

def dashboard(db: Session):
    return {
        "products": db.query(models.Product).count(),
        "customers": db.query(models.Customer).count(),
        "suppliers": db.query(models.Supplier).count(),
        "orders": db.query(models.SalesOrder).count(),
        "revenue": round(db.query(func.coalesce(func.sum(models.SalesOrder.total_amount), 0)).filter(models.SalesOrder.status == "completed").scalar() or 0, 2),
        "low_stock": db.query(models.Product).filter(models.Product.stock_qty <= models.Product.reorder_level).count()
    }

def seed(db: Session):
    if db.query(models.Product).count() or db.query(models.Customer).count(): return {"message":"Sample data already exists"}
    customer = models.Customer(name="Acme Retail", email="buyer@acme.example", phone="9876543210", address="Pune, India")
    db.add(customer)
    db.add_all([
        models.Supplier(name="Tech Supplies", email="sales@tech.example", phone="9000000001", company="Tech Supplies Pvt Ltd"),
        models.Supplier(name="Office Mart", email="hello@office.example", phone="9000000002", company="Office Mart")
    ])
    db.flush()
    for p in [
        models.Product(sku="LAP-001", name="Business Laptop", category="Electronics", unit_price=55000, stock_qty=12, reorder_level=4),
        models.Product(sku="MOU-001", name="Wireless Mouse", category="Accessories", unit_price=850, stock_qty=25, reorder_level=8),
        models.Product(sku="KEY-001", name="Mechanical Keyboard", category="Accessories", unit_price=2200, stock_qty=3, reorder_level=5),
        models.Product(sku="MON-001", name="24-inch Monitor", category="Electronics", unit_price=12500, stock_qty=7, reorder_level=3)
    ]:
        db.add(p); db.flush()
        db.add(models.InventoryMovement(product_id=p.id, movement_type="opening", quantity_change=p.stock_qty, reference="OPENING", note="Demo opening stock"))
    db.commit()
    return {"message":"Sample data created"}
