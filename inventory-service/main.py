from fastapi import FastAPI,HTTPException
from models import ProductDetails,CreateProduct,InventoryUpdate,CreateReservation

app=FastAPI()

InInventory=[{"product_id":1,"product_name":"iPhone 17 Pro Max","quantity":12,"price":3000},
             {"product_id":2,"product_name":"iPhone 16","quantity":53,"price":700},
             {"product_id":3,"product_name":"iPhone 15 Pro","quantity":37,"price":250}]
Reservations = [{"order_id": 101,"product_id": 1,"quantity": 2,"status": "reserved"},
    {"order_id": 102,"product_id": 2,"quantity": 1,"status": "reserved"}]

#Create
@app.post("/inventory",status_code=201)
def add_to_inventory(product:CreateProduct):
  for item in InInventory:
    if product.product_id!=item["product_id"]:
      continue
    else:
      raise HTTPException(status_code=409,detail="This product already exists in the inventory")
  InInventory.append(product.model_dump()) 
  return {"message":"Product added successfully."}

@app.post("/reservation", status_code=201)
def reserve_inventory(product: CreateReservation):

    for item in InInventory:

        if product.product_id == item["product_id"]:
            reserved_quantity = 0
            for reservation in Reservations:
                if reservation["product_id"] == product.product_id:
                    if reservation["status"] == "reserved":
                        reserved_quantity += reservation["quantity"]
            available_quantity = item["quantity"] - reserved_quantity
            if product.quantity <= 0:
                raise HTTPException(status_code=422,detail="Reservation quantity must be greater than zero.")
            if product.quantity <= available_quantity:
                Reservations.append({
                    "order_id": product.order_id,
                    "product_id": product.product_id,
                    "quantity": product.quantity,
                    "status": "reserved"
                })
                return {"message": "Inventory successfully reserved."}
            raise HTTPException(status_code=409,detail="Not enough stock available.")
    raise HTTPException(status_code=404,detail="This particular product ID is not in inventory.")
  
#Read
@app.get("/inventory/{product_id}",response_model=ProductDetails)
def check_item(product_id:int):
  for item in InInventory:
    if item.get("product_id")==product_id:
      return item
  raise HTTPException(status_code=404,detail="This particular product id is not in inventory")



#Update
@app.put("/inventory/{product_id}/quantity",response_model=ProductDetails)
def update_inventory(product_id:int,product:InventoryUpdate):
  for item in InInventory:
    if item.get("product_id")==product_id:
      item["quantity"]=product.quantity
      return item
  raise HTTPException(status_code=404,detail="Product not found.")

@app.patch("/reservations/{order_id}/release")
def release_inventory(order_id: int):

    for item in Reservations:
       if item["order_id"] == order_id:

            if item["status"] == "released":
                raise HTTPException(status_code=409,detail="This reservation has already been released.")

            if item["status"] != "reserved":
                raise HTTPException(status_code=409,detail="This reservation cannot be released.")
            item["status"] = "released"

            return {"message": "Inventory successfully released.","order_id": order_id}

    raise HTTPException(status_code=404,detail="No reservation found for this order.")


#Delete
@app.delete("/inventory/{product_id}")
def delete_item(product_id:int):
  for index, item in enumerate(InInventory):
    if item.get("product_id")==product_id:
      InInventory.pop(index)
      return {"status": "deleted", "product_id": product_id}
  raise HTTPException(status_code=404,detail="Product not found.")


