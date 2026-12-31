from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from models import OrderDetails, NewOrder, UpdateOrder
import db_models
from database import engine, SessionLocal

import httpx

db_models.Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def find_order(db: Session, order_id: int):
    query = db.query(db_models.Order)
    query = query.filter(db_models.Order.order_id == order_id)
    order = query.with_for_update().first()  # lock it while we work on it
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    return order


def change_status(db: Session, order_id: int, allowed: list, new_status: str):
    order = find_order(db, order_id)
    if order.status not in allowed:
        raise HTTPException(status_code=409, detail=f"A {order.status} order can't become {new_status}.")
    order.status = new_status
    db.commit()
    db.refresh(order)
    return order


@app.post("/orders", status_code=201)
def add_to_orders(order: NewOrder, db: Session = Depends(get_db)):
    query = db.query(db_models.Order)
    query = query.filter(db_models.Order.order_id == order.order_id)
    if query.first() is not None:
        raise HTTPException(status_code=409, detail="This order ID already exists.")

    new_order = db_models.Order(**order.model_dump())
    new_order.status = "pending"
    db.add(new_order)
    db.commit()
    response = httpx.post(
    "http://localhost:8002/reservation",
    json={
        "order_id": order.order_id,
        "product_id": order.product_id,
        "quantity": order.quantity
    }
)
    product_response = httpx.get(f"http://localhost:8002/inventory/{order.product_id}")

    product = product_response.json()
    print(product)
    amount = product["price"] * order.quantity
    payment_response = httpx.post("http://localhost:8003/payments",json={"order_id": order.order_id,"amount": amount})
    return payment_response.json()


@app.get("/orders/{order_id}", response_model=OrderDetails)
def check_order(order_id: int, db: Session = Depends(get_db)):
    query = db.query(db_models.Order)
    order = query.filter(db_models.Order.order_id == order_id).first()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    return order


@app.put("/orders/{order_id}/quantity", response_model=OrderDetails)
def update_order(order_id: int, changes: UpdateOrder, db: Session = Depends(get_db)):
    order = find_order(db, order_id)
    if order.status != "pending":
        raise HTTPException(status_code=409, detail="Only pending orders can be updated.")
    order.quantity = changes.quantity
    db.commit()
    db.refresh(order)
    return order


@app.put("/orders/{order_id}/process", response_model=OrderDetails)
def process_order(order_id: int, db: Session = Depends(get_db)):
    return change_status(db, order_id, ["pending"], "processing")


@app.put("/orders/{order_id}/confirm", response_model=OrderDetails)
def confirm_order(order_id: int, db: Session = Depends(get_db)):
    return change_status(db, order_id, ["processing"], "confirmed")


@app.put("/orders/{order_id}/cancel", response_model=OrderDetails)
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    return change_status(db, order_id, ["pending", "processing"], "cancelled")


@app.delete("/orders/{order_id}")
def delete_order(order_id: int, db: Session = Depends(get_db)):
    order = find_order(db, order_id)
    db.delete(order)
    db.commit()
    return {"status": "deleted", "order_id": order_id}