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
    new_order = db_models.Order(**order.model_dump())
    new_order.status = "pending"

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    try:
        product_response = httpx.get(
            f"http://inventory-service:8002/inventory/{order.product_id}"
        )
        product_response.raise_for_status()

        product = product_response.json()
        amount = product["price"] * order.quantity

        # Reserve inventory
        response = httpx.post(
            "http://inventory-service:8002/reservation",
            json={"order_id": new_order.order_id,"product_id": order.product_id,"quantity": order.quantity}
        )
        response.raise_for_status()

        payment_response = httpx.post(
            "http://payments-service:8003/payments",
            json={
                "order_id": new_order.order_id,
                "amount": amount
            }
        )
        payment_response.raise_for_status()

    except httpx.HTTPStatusError as error:
        raise HTTPException(status_code=502,detail=f"A downstream service returned an error: {error.response.text}")

    except httpx.RequestError:
        raise HTTPException(status_code=503,detail="A required service is currently unavailable.")

    return {"order_id": new_order.order_id,"payment": payment_response.json()}


@app.get("/orders/{order_id}", response_model=OrderDetails)
def check_order(order_id: int, db: Session = Depends(get_db)):
    query = db.query(db_models.Order)
    order = query.filter(db_models.Order.order_id == order_id).first()
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")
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


