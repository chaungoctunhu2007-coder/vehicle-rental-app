from datetime import datetime
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    require_admin,
)

app = FastAPI(
    title="Vehicle Rental API",
    version="1.0.0",
    description="API Backend lõi cho ứng dụng cho thuê phương tiện giao thông (Nhóm Nhật Tiến).",
)

ALLOWED_TRANSITIONS = {
    "pending": {"confirmed", "cancelled"},
    "confirmed": {"active", "cancelled"},
    "active": {"completed"},
    "completed": set(),
    "cancelled": set(),
}

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str
    role: str = "renter"

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class StationCreate(BaseModel):
    name: str
    address: str
    is_active: bool = True

class VehicleCreate(BaseModel):
    station_id: Optional[int] = None
    plate_number: str
    vehicle_type: str
    hourly_rate: float = Field(gt=0)
    status: str = "available"

class RentalCreate(BaseModel):
    vehicle_id: int
    start_time: datetime
    end_time: datetime

class RentalStatusUpdate(BaseModel):
    next_status: str

@app.get("/health", tags=["System"])
def health():
    return {"status": "ok"}

@app.post("/auth/register", tags=["Auth"], status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    if body.role not in {"renter", "admin"}:
        raise HTTPException(status_code=400, detail="Role phải là renter hoặc admin")
    try:
        row = db.execute(
            text("""
                INSERT INTO users (email, password_hash, full_name, role)
                VALUES (:email, :password_hash, :full_name, :role)
                RETURNING id, email, full_name, role
            """),
            {
                "email": body.email,
                "password_hash": hash_password(body.password),
                "full_name": body.full_name,
                "role": body.role,
            },
        ).mappings().first()
        db.commit()
        return dict(row)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email đã tồn tại")

@app.post("/auth/login", tags=["Auth"])
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.execute(
        text("SELECT id, email, password_hash, full_name, role FROM users WHERE email = :email"),
        {"email": body.email},
    ).mappings().first()
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Sai email hoặc mật khẩu")
    token = create_access_token(user["id"], user["role"])
    return {"access_token": token, "token_type": "bearer", "role": user["role"]}

@app.get("/stations", tags=["Stations"])
def list_stations(db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT * FROM stations ORDER BY id")).mappings().all()
    return [dict(r) for r in rows]

@app.post("/stations", tags=["Stations"], status_code=201, dependencies=[Depends(require_admin)])
def create_station(body: StationCreate, db: Session = Depends(get_db)):
    row = db.execute(
        text("""
            INSERT INTO stations (name, address, is_active)
            VALUES (:name, :address, :is_active)
            RETURNING *
        """),
        body.model_dump(),
    ).mappings().first()
    db.commit()
    return dict(row)

@app.delete("/stations/{station_id}", tags=["Stations"], dependencies=[Depends(require_admin)])
def delete_station(station_id: int, db: Session = Depends(get_db)):
    res = db.execute(text("DELETE FROM stations WHERE id = :id"), {"id": station_id})
    db.commit()
    if res.rowcount == 0:
        raise HTTPException(status_code=404, detail="Không tìm thấy trạm")
    return {"deleted": True, "station_id": station_id}

@app.get("/vehicles", tags=["Vehicles"])
def list_vehicles(station_id: Optional[int] = None, db: Session = Depends(get_db)):
    if station_id is not None:
        rows = db.execute(
            text("SELECT * FROM vehicles WHERE station_id = :station_id ORDER BY id"),
            {"station_id": station_id},
        ).mappings().all()
    else:
        rows = db.execute(text("SELECT * FROM vehicles ORDER BY id")).mappings().all()
    return [dict(r) for r in rows]

@app.post("/vehicles", tags=["Vehicles"], status_code=201, dependencies=[Depends(require_admin)])
def create_vehicle(body: VehicleCreate, db: Session = Depends(get_db)):
    try:
        row = db.execute(
            text("""
                INSERT INTO vehicles (station_id, plate_number, vehicle_type, hourly_rate, status)
                VALUES (:station_id, :plate_number, :vehicle_type, :hourly_rate, :status)
                RETURNING *
            """),
            body.model_dump(),
        ).mappings().first()
        db.commit()
        return dict(row)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Biển số đã tồn tại hoặc trạm không hợp lệ")

@app.delete("/vehicles/{vehicle_id}", tags=["Vehicles"], dependencies=[Depends(require_admin)])
def delete_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    res = db.execute(text("DELETE FROM vehicles WHERE id = :id"), {"id": vehicle_id})
    db.commit()
    if res.rowcount == 0:
        raise HTTPException(status_code=404, detail="Không tìm thấy phương tiện")
    return {"deleted": True, "vehicle_id": vehicle_id}

@app.post("/rentals", tags=["Rentals"], status_code=201)
def create_rental(
    body: RentalCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if body.end_time <= body.start_time:
        raise HTTPException(status_code=400, detail="end_time phải lớn hơn start_time")

    vehicle = db.execute(
        text("SELECT id, hourly_rate FROM vehicles WHERE id = :id"),
        {"id": body.vehicle_id},
    ).mappings().first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Không tìm thấy phương tiện")

    conflict = db.execute(
        text("""
            SELECT id FROM rentals
            WHERE vehicle_id = :vehicle_id
              AND status IN ('pending', 'confirmed', 'active')
              AND tstzrange(start_time, end_time) && tstzrange(:start_time, :end_time)
            LIMIT 1
        """),
        {
            "vehicle_id": body.vehicle_id,
            "start_time": body.start_time,
            "end_time": body.end_time,
        },
    ).first()
    if conflict:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Xe đã có đơn thuê trùng khung giờ này",
        )

    hours = (body.end_time - body.start_time).total_seconds() / 3600
    total_amount = round(hours * float(vehicle["hourly_rate"]), 2)

    try:
        row = db.execute(
            text("""
                INSERT INTO rentals (user_id, vehicle_id, start_time, end_time, status, total_amount)
                VALUES (:user_id, :vehicle_id, :start_time, :end_time, 'pending', :total_amount)
                RETURNING *
            """),
            {
                "user_id": current_user["user_id"],
                "vehicle_id": body.vehicle_id,
                "start_time": body.start_time,
                "end_time": body.end_time,
                "total_amount": total_amount,
            },
        ).mappings().first()
        db.commit()
        return dict(row)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Đơn thuê bị trùng lịch trên hệ thống")

@app.patch("/rentals/{rental_id}/status", tags=["Rentals"])
def update_rental_status(
    rental_id: int,
    body: RentalStatusUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rental = db.execute(
        text("SELECT id, user_id, status FROM rentals WHERE id = :id"),
        {"id": rental_id},
    ).mappings().first()
    if not rental:
        raise HTTPException(status_code=404, detail="Không tìm thấy đơn thuê")

    if current_user["role"] != "admin" and rental["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Bạn không có quyền sửa đơn thuê này")

    current_status = rental["status"]
    if body.next_status not in ALLOWED_TRANSITIONS.get(current_status, set()):
        raise HTTPException(
            status_code=400,
            detail=f"Không thể chuyển trạng thái từ '{current_status}' sang '{body.next_status}'",
        )

    row = db.execute(
        text("UPDATE rentals SET status = :status WHERE id = :id RETURNING *"),
        {"status": body.next_status, "id": rental_id},
    ).mappings().first()
    db.commit()
    return dict(row)
