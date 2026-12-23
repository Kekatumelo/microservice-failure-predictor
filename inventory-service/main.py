from fastapi import FastAPI,HTTPException
from schema import ProductDetails,CreateProduct,InventoryUpdate

app=FastAPI()

InInventory=[{"product_id":1,"product_name":"iPhone 17 Pro Max","quantity":12,"price":3000},
             {"product_id":2,"product_name":"iPhone 16","quantity":53,"price":700},
             {"product_id":3,"product_name":"iPhone 15 Pro","quantity":37,"price":250}]

#Create
@app.post("/inventory")
def add_to_inventory(product:CreateProduct):
  for item in InInventory:
    if product.product_id!=item["product_id"]:
      continue
    else:
      raise HTTPException(status_code=409,detail="This product already exists in the inventory")
  InInventory.append(product.model_dump()) 
  return {"message":"Product added successfully."}
#Read
@app.get("/inventory/{product_id}",response_model=ProductDetails)
def check_item(product_id:int):
  for item in InInventory:
    if item.get("product_id")==product_id:
      return item
  raise HTTPException(status_code=404,detail="This particular product id is not in inventory")

#Update
@app.put("/inventory/quantity",response_model=ProductDetails)
def update_inventory(product:InventoryUpdate):
  for item in InInventory:
    if item.get("product_id")==product.product_id:
      item["quantity"]=product.quantity
      return item
  raise HTTPException(status_code=404,detail="Product not found.")

#Delete
@app.delete("/inventory/{product_id}")
def delete_item(product_id:int):
  for index, item in enumerate(InInventory):
    if item.get("product_id")==product_id:
      InInventory.pop(index)
      return {"status": "deleted", "product_id": product_id}
  raise HTTPException(status_code=404,detail="Product not found.")


