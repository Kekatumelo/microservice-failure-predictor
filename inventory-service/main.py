from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from models import ProductDetails, CreateProduct, InventoryUpdate, CreateReservation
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

def find_product(db: Session, product_id: int):
    query = db.query(db_models.Products)
    query = query.filter(db_models.Products.product_id == product_id)
    return query.with_for_update().first()


def total_reserved(db: Session, product_id: int):
    query = db.query(db_models.Reservation)
    query = query.filter(db_models.Reservation.product_id == product_id)
    query = query.filter(db_models.Reservation.status == "reserved")

    total = 0
    for reservation in query.all():
        total += reservation.quantity
    return total

@app.post("/inventory", status_code=201)
def add_to_inventory(product: CreateProduct, db: Session = Depends(get_db)):
    new_product = db_models.Products(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return {"message": "Product added successfully.","product_id": new_product.product_id}


@app.post("/reservation", status_code=201)
def reserve_inventory(product: CreateReservation, db: Session = Depends(get_db)):
    
    item = find_product(db, product.product_id)
    available = item.quantity - total_reserved(db, product.product_id)
    if product.quantity > available:
        raise HTTPException(status_code=409, detail="Not enough stock available.")

    new_reservation = db_models.Reservation(
        order_id=product.order_id,
        product_id=product.product_id,
        quantity=product.quantity,
        status="reserved",
    )
    db.add(new_reservation)
    db.commit()

    return {"message": "Inventory successfully reserved."}

@app.get("/inventory/{product_id}", response_model=ProductDetails)
def check_item(product_id: int, db: Session = Depends(get_db)):
    query = db.query(db_models.Products)
    product = query.filter(db_models.Products.product_id == product_id).first()

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")

    return product


@app.post("/reservation/{order_id}/fulfil")
def fulfil_reservation(order_id: int, db: Session = Depends(get_db)):

    reservations = db.query(db_models.Reservation)
    reservations = reservations.filter(
        db_models.Reservation.order_id == order_id,
        db_models.Reservation.status == "reserved"
    )
    reservations = reservations.with_for_update().all()

    if not reservations:
        raise HTTPException(status_code=404,detail="No active reservations found for this order.")

    for reservation in reservations:

        item = find_product(db, reservation.product_id)

        if item is None:
            raise HTTPException(status_code=404,detail="Reserved product could not be found.")

        if item.quantity < reservation.quantity:
            raise HTTPException(status_code=409,detail="Insufficient inventory to fulfil reservation.")

        item.quantity -= reservation.quantity
        reservation.status = "fulfilled"

    db.commit()

    return {"message": "Reservation successfully fulfilled.","order_id": order_id}



@app.put("/inventory/{product_id}/quantity", response_model=ProductDetails)
def update_inventory(product_id: int, product: InventoryUpdate, db: Session = Depends(get_db)):
    item = find_product(db, product_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Product not found.")

    if product.quantity < total_reserved(db, product_id):
        raise HTTPException(status_code=409, detail="Quantity is below reserved stock.")

    item.quantity = product.quantity
    db.commit()
    db.refresh(item)

    return item


@app.patch("/reservations/{order_id}/release")
def release_inventory(order_id: int, db: Session = Depends(get_db)):
    query = db.query(db_models.Reservation)
    query = query.filter(db_models.Reservation.order_id == order_id)
    reservations = query.with_for_update().all()

    if len(reservations) == 0:
        raise HTTPException(status_code=404, detail="No reservation found for this order.")

    released_count = 0
    for reservation in reservations:
      if reservation.status == "reserved":
        reservation.status = "released"
        released_count += 1

    if released_count == 0:
        raise HTTPException(status_code=409, detail="This order has nothing left to release.")

    db.commit()

    return {"message": "Inventory successfully released.", "order_id": order_id}


@app.delete("/inventory/{product_id}")
def delete_item(product_id: int, db: Session = Depends(get_db)):
    item = find_product(db, product_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Product not found.")

    query = db.query(db_models.Reservation)
    query = query.filter(db_models.Reservation.product_id == product_id)
    if query.first() is not None:
        raise HTTPException(status_code=409, detail="Product has reservations and can't be deleted.")

    db.delete(item)
    db.commit()

    return {"status": "deleted", "product_id": product_id}