# vehicle-rental-app
Ứng dụng cho thuê phương tiện giao thông
# Vehicle Rental App

Hệ thống backend & tài liệu cho đề tài **Xây dựng ứng dụng cho thuê phương tiện giao thông**.

## Cấu trúc thư mục
- `backend/`: Mã nguồn API lõi, xác thực/phân quyền, đặt thuê, kiểm tra trùng lịch, máy trạng thái đơn.
- `database/`: SQL migrations, sơ đồ dữ liệu.
- `docs/`: Tài liệu OpenAPI/Swagger, báo cáo tiểu luận (Chương 1, Kết luận, bản tổng hợp).

## Chạy cục bộ
1. Copy `.env.example` thành `.env` và điền thông tin kết nối.
2. Cài dependencies theo hướng dẫn trong `backend/`.
3. Chạy migration trong `database/`.
4. Khởi động server và kiểm tra Swagger/OpenAPI docs.

## Quy ước nhánh & commit
- Nhánh chính: `main`
- Nhánh làm việc: `feat/<ten>`, `fix/<ten>`, `docs/<ten>`
