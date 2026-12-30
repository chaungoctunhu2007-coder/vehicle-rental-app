# Vehicle Rental Application

Ứng dụng cho thuê phương tiện giao thông (Nhóm Nhật Tiến).

## Cấu trúc phần Backend Core & Database (Thành viên 1)
- `database/migrations/001_init.sql`: Schema PostgreSQL (5 bảng + `btree_gist` chống trùng lịch).
- `backend/app/`: FastAPI app, SQLAlchemy DB connection, JWT auth, CRUD & booking state machine.
- `docs/openapi.json`: Đặc tả OpenAPI/Swagger.
- `docs/report/`: Phân công Thành viên 1, nháp Chương 1, Kết luận & hướng dẫn gộp báo cáo.
