from fastapi import FastAPI,HTTPException
from models import OrderDetails,NewOrder,UpdateOrder

app = FastAPI()

Orders=[{"order_id":9,"product_id":1,"quantity":3,"customer_id":101,"status":"pending"},
    {"order_id":11,"product_id":2,"quantity":5, "customer_id":102,"status":"cancelled"},
    {"order_id":13,"product_id":3 ,"quantity":2, "customer_id":103,"status":"confirmed"}]

#Create
@app.post("/orders",status_code=201)
def add_to_orders(order:NewOrder):
  for entry in Orders:
    if order.order_id!=entry["order_id"]:
      continue
    else:
      raise HTTPException(status_code=409,detail="This order ID already exists in orders")
  order_dict= order.model_dump()
  order_dict.update({"status": "pending"}) 
  Orders.append(order_dict) 
  return {"message":"Order added.Awaiting confirmation."}

#Read
@app.get("/orders/{order_id}",response_model=OrderDetails)
def check_orders(order_id:int):
  for entry in Orders:
    if entry.get("order_id")==order_id:
      return entry
  raise HTTPException(status_code=404,detail="This particular order id is not in Orders")

#Update
@app.put("/orders/{order_id}/quantity",response_model=OrderDetails)
def update_order(order_id:int,order:UpdateOrder):
  for entry in Orders:
    if entry.get("order_id")==order_id:
      entry["quantity"]=order.quantity
      return entry
  raise HTTPException(status_code=404,detail="Order not found.")

@app.put("/orders/{order_id}/status")
def update_order_status(order_id:int):
  for entry in Orders:
    if entry.get("order_id")==order_id:
      entry["status"]="confirmed"
      return entry
  raise HTTPException(status_code=404,detail="Order not found")


#Delete
@app.delete("/orders/{order_id}")
def delete_order(order_id:int):
  for index, entry in enumerate(Orders):
    if entry.get("order_id")==order_id:
      Orders.pop(index)
      return {"status": "deleted", "order_id": order_id}
  raise HTTPException(status_code=404,detail="Order not found.")    

