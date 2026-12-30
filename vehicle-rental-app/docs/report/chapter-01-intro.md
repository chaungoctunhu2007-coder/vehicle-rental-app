# Chương 1: Mở đầu

## 1.1. Đặt vấn đề
Ứng dụng cho thuê phương tiện giao thông cần đảm bảo dữ liệu đồng nhất (người dùng, trạm, xe, đơn thuê, thanh toán) và tránh tình trạng đặt trùng khung giờ trên cùng một phương tiện.

## 1.2. Mục tiêu
- Thiết kế cơ sở dữ liệu quan hệ và ràng buộc chống trùng lịch.
- Xây dựng API backend lõi (đăng ký/đăng nhập, phân quyền, CRUD phương tiện & trạm, đặt thuê, máy trạng thái đơn thuê).
- Cung cấp tài liệu OpenAPI/Swagger để các thành viên và frontend dễ tích hợp.

## 1.3. Phạm vi thực hiện
Tập trung vào Backend Core, Cơ sở dữ liệu và tài liệu API; không tách riêng mã nguồn Frontend trong phạm vi của Thành viên 1.

## 1.4. Phương pháp thực hiện
Chia nhánh Git theo tính năng (`feat/backend-core-db`), quản lý migration SQL theo phiên bản và tổng hợp báo cáo sau khi nhận đủ chương từ các thành viên.
