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


# Create
@app.post("/inventory", status_code=201)
def add_to_inventory(product: CreateProduct, db: Session = Depends(get_db)):

    for item in db.query(db_models.Products).all():
        if product.product_id != item.product_id:
            continue
        else:
            raise HTTPException(
                status_code=409,
                detail="This product already exists in the inventory"
            )

    new_product = db_models.Products(**product.model_dump())

    db.add(new_product)
    db.commit()

    return {"message": "Product added successfully."}


from sqlalchemy import func

@app.post("/reservation", status_code=201)
def reserve_inventory(product: CreateReservation, db: Session = Depends(get_db)):
    if product.quantity <= 0:
        raise HTTPException(status_code=422,detail="Reservation quantity must be greater than zero.")
    item = (db.query(db_models.Products).filter(db_models.Products.product_id == product.product_id).with_for_update().first())

    if item is None:
        raise HTTPException(status_code=404,detail="This particular product ID is not in inventory.")

    reserved_quantity = (
        db.query(func.coalesce(func.sum(db_models.Reservation.quantity), 0))
        .filter(db_models.Reservation.product_id == product.product_id,db_models.Reservation.status == "reserved",).scalar())

    if product.quantity > item.quantity - reserved_quantity:
        raise HTTPException(status_code=409, detail="Not enough stock available.")

    db.add(db_models.Reservation(order_id=product.order_id,product_id=product.product_id,quantity=product.quantity,status="reserved",))
    db.commit()

    return {"message": "Inventory successfully reserved."}
# Read
@app.get("/inventory/{product_id}", response_model=ProductDetails)
def check_item(product_id: int, db: Session = Depends(get_db)):
  product= db.query(db_models.Products).filter(db_models.Products.product_id==product_id).first()

  if product is None:
    raise HTTPException(status_code=404,detail="This particular product id is not in inventory")
  return product

# Update
@app.put("/inventory/{product_id}/quantity", response_model=ProductDetails)
def update_inventory(product_id: int, product: InventoryUpdate, db: Session = Depends(get_db)):

  item_query = db.query(db_models.Products).filter(db_models.Products.product_id == product_id)
  item=item_query.first()
  if item==None:
    raise HTTPException(status_code=404,detail="Product not found.")

  item_query.update({})

  db.commit()

  return {"Data":"successful"}


@app.patch("/reservations/{order_id}/release")
def release_inventory(order_id: int, db: Session = Depends(get_db)):

    item = db.query(db_models.Reservation).filter(
        db_models.Reservation.order_id == order_id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="No reservation found for this order."
        )

    if str(item.status) == "released":
        raise HTTPException(
            status_code=409,
            detail="This reservation has already been released."
        )

    if str(item.status) != "reserved":
      raise HTTPException(status_code=409,detail="This reservation cannot be released.")

    item.status = "released"

    db.commit()
    db.refresh(item)

    return {
        "message": "Inventory successfully released.",
        "order_id": order_id
    }


# Delete
@app.delete("/inventory/{product_id}")
def delete_item(product_id: int, db: Session = Depends(get_db)):
  product=db.query(db_models.Products).filter(db_models.Products.product_id==product_id)
  if product.first()==None:
    raise HTTPException(status_code=404,detail="Product not found.")
  product.delete(synchronize_session=False)
            
  db.commit()

  return {"status": "deleted","product_id": product_id}

            