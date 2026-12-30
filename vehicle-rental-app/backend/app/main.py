from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel

app = FastAPI(title="Vehicle Rental API", version="0.1.0")

# Máy trạng thái đơn thuê hợp lệ
ALLOWED_TRANSITIONS = {
    "pending": {"confirmed", "cancelled"},
    "confirmed": {"active", "cancelled"},
    "active": {"completed"},
    "completed": set(),
    "cancelled": set(),
}

class RentalStatusUpdate(BaseModel):
    next_status: str

def require_admin(x_role: str = Header(default="renter")):
    if x_role != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/stations", dependencies=[Depends(require_admin)])
def create_station(name: str, address: str):
    return {"name": name, "address": address, "status": "created"}

@app.patch("/rentals/{rental_id}/status")
def update_rental_status(rental_id: int, current_status: str, body: RentalStatusUpdate):
    allowed = ALLOWED_TRANSITIONS.get(current_status, set())
    if body.next_status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot transition from {current_status} to {body.next_status}",
        )
    return {"rental_id": rental_id, "status": body.next_status}
