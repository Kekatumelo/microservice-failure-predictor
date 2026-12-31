from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from models import PaymentDetails, PaymentRequest
import db_models
from database import engine, SessionLocal

db_models.Base.metadata.create_all(bind=engine)

app = FastAPI()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def find_payment(db: Session, payment_id: int):
    query = db.query(db_models.Payment)
    query = query.filter(db_models.Payment.payment_id == payment_id)
    payment = query.with_for_update().first()
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found.")
    return payment


def change_status(db: Session, payment_id: int, allowed: list, new_status: str):
    payment = find_payment(db, payment_id)
    if payment.status not in allowed:
        raise HTTPException(status_code=409, detail=f"A {payment.status} payment can't become {new_status}.")
    payment.status = new_status
    db.commit()
    db.refresh(payment)
    return payment


@app.post("/payments", status_code=201)
def add_to_payments(payment: PaymentRequest, db: Session = Depends(get_db)):
    
    new_payment = db_models.Payment(**payment.model_dump())
    new_payment.status = "pending"
    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)
    return {"message": "Payment invoked. Awaiting confirmation.","payment_id":new_payment.payment_id}


@app.get("/payments/{payment_id}", response_model=PaymentDetails)
def check_payment(payment_id: int, db: Session = Depends(get_db)):
    query = db.query(db_models.Payment)
    payment = query.filter(db_models.Payment.payment_id == payment_id).first()
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found.")
    return payment


@app.get("/payments/order/{order_id}", response_model=list[PaymentDetails])
def payments_by_order(order_id: int, db: Session = Depends(get_db)):
    query = db.query(db_models.Payment)
    payments = query.filter(db_models.Payment.order_id == order_id).all()
    if len(payments) == 0:
        raise HTTPException(status_code=404, detail="No payments found for this order.")
    return payments


@app.put("/payments/{payment_id}/process", response_model=PaymentDetails)
def process_payment(payment_id: int, db: Session = Depends(get_db)):
    return change_status(db, payment_id, ["pending"], "processing")


@app.put("/payments/{payment_id}/success", response_model=PaymentDetails)
def confirm_payment(payment_id: int, db: Session = Depends(get_db)):
    return change_status(db, payment_id, ["processing"], "successful")


@app.put("/payments/{payment_id}/decline", response_model=PaymentDetails)
def decline_payment(payment_id: int, db: Session = Depends(get_db)):
    return change_status(db, payment_id, ["pending", "processing"], "declined")


@app.delete("/payments/{payment_id}")
def delete_payment(payment_id: int, db: Session = Depends(get_db)):
    payment = find_payment(db, payment_id)
    if payment.status == "successful":
        raise HTTPException(status_code=409, detail="Successful payments can't be deleted.")
    db.delete(payment)
    db.commit()
    return {"status": "deleted", "payment_id": payment_id}