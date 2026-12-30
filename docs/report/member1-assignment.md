# Phân công Thành viên 1 — Backend Core & Cơ sở dữ liệu

- **Phụ trách**: Châu Ngọc Tú Như (`@chaungoctunhu2007-coder`)
- **Phạm vi code & DB**:
  - Thiết kế schema PostgreSQL (`users`, `stations`, `vehicles`, `rentals`, `payments`) + ràng buộc chống trùng lịch (`btree_gist`) trong `database/migrations/001_init.sql`.
  - Xây dựng API lõi FastAPI: đăng ký/đăng nhập JWT, phân quyền `renter`/`admin`, CRUD trạm & phương tiện, đặt thuê + kiểm tra trùng lịch, máy trạng thái đơn thuê.
  - Xuất tài liệu OpenAPI/Swagger (`docs/openapi.json`).
- **Phạm vi báo cáo (làm Word `.docx` -> xuất PDF sau khi gom TV2–TV5)**:
  - Chương 1 (Mở đầu), Kết luận & Hướng phát triển, và tổng hợp báo cáo cuối.
