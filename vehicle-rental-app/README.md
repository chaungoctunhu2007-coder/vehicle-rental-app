# Vehicle Rental App

Hệ thống backend & tài liệu cho đề tài **Xây dựng ứng dụng cho thuê phương tiện giao thông**.

## Cấu trúc thư mục
- `backend/`: Mã nguồn API lõi, xác thực/phân quyền, đặt thuê, kiểm tra trùng lịch, máy trạng thái đơn.
  - `app/`: Mã nguồn chính của backend.
  - `tests/`: Unit test / integration test.
- `database/`: SQL migrations, sơ đồ dữ liệu.
  - `migrations/`: Các file SQL tạo/cập nhật bảng.
- `docs/`: Tài liệu OpenAPI/Swagger, báo cáo tiểu luận (Chương 1, Kết luận, bản tổng hợp).
  - `report/`: Nội dung báo cáo từng phần của các thành viên.
- `frontend/`: (Dự phòng nếu nhóm có làm giao diện riêng).

## Chạy cục bộ
1. Copy `backend/.env.example` thành `backend/.env` và điền thông tin kết nối.
2. Cài dependencies theo hướng dẫn trong `backend/`.
3. Chạy migration trong `database/migrations/`.
4. Khởi động server và kiểm tra Swagger/OpenAPI docs.

## Quy ước nhánh & commit
- Nhánh chính: `main`
- Nhánh làm việc: `feat/<ten>`, `fix/<ten>`, `docs/<ten>`
