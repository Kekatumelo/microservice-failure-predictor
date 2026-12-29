from fastapi import FastAPI,HTTPException
from models import PaymentDetails,PaymentRequest

app = FastAPI()

Payments = [{"payment_id": 1, "order_id": 9, "amount": 4500.00, "status": "pending"},{"payment_id": 2, "order_id": 11, "amount": 1200.00, "status": "successful"},{"payment_id": 3, "order_id": 13, "amount": 850.00, "status": "declined"}]


#Create
@app.post("/payments", status_code=201)
def add_to_payments(payment: PaymentRequest):
    for entry in Payments:
        if payment.payment_id == entry["payment_id"]:
            raise HTTPException(status_code=409, detail="This payment ID already exists in payments")

    payment_dict = payment.model_dump()
    payment_dict.update({"status": "pending"})
    Payments.append(payment_dict)
    return {"message": "Payment invoked. Awaiting confirmation."}

# Read
@app.get("/payments/{payment_id}", response_model=PaymentDetails)
def check_payments(payment_id: int):
    for entry in Payments:
        if entry.get("payment_id") == payment_id:
            return entry
    raise HTTPException(status_code=404, detail="This particular payment ID is not in Payments")

@app.get("/payments/order/{order_id}")
def payment_by_order(order_id:int):
  for entry in Payments:
    if entry.get("order_id")==order_id:
        return entry
  raise HTTPException(status_code=404, detail="This particular Order ID is not in Payments")

@app.put("/payments/{payment_id}/process", response_model=PaymentDetails)
def process_payment(payment_id: int):
    for entry in Payments:
        if entry["payment_id"] == payment_id:
            if entry["status"] != "pending":
                raise HTTPException(status_code=409, detail="Only pending or processing payments can be confirmed.")
            entry["status"] = "processing"
            return entry
    raise HTTPException(status_code=404, detail="Payment not found.")

# Confirm order
@app.put("/payments/{payment_id}/success", response_model= PaymentDetails)
def confirm_payment(payment_id: int):
    for entry in Payments:
        if entry["payment_id"] == payment_id:
            if entry["status"] not in ["pending","processing"]:
                raise HTTPException(status_code=409, detail="Only processing payments can be confirmed.")
            entry["status"] = "successful"
            return entry
    raise HTTPException(status_code=404, detail="Payment not found.")

# Cancel order
@app.put("/payments/{payment_id}/decline", response_model=PaymentDetails)
def decline_payment(payment_id: int):
    for entry in Payments:
        if entry["payment_id"] == payment_id:
            if entry["status"] not in ["pending","processing"]:
                raise HTTPException(status_code=409, detail="Only pending or processing payments can be declined.")
            entry["status"] = "declined"
            return entry
    raise HTTPException(status_code=404, detail="Payment not found.")

# Delete
@app.delete("/payments/{payment_id}")
def delete_payment(payment_id: int):
    for index, entry in enumerate(Payments):
        if entry.get("payment_id") == payment_id:
            Payments.pop(index)
            return {"status": "deleted", "payment_id": payment_id}
    raise HTTPException(status_code=404, detail="Payment not found.")
