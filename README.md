# Sơ đồ top-down: Hệ thống điều phối dạy thay

Sơ đồ chia dự án **Hệ thống điều phối dạy thay** (web app cho trường phổ thông cấp 1–3) theo cách top-down. Gốc là dự án; các nhánh là những phần phải xong thì dự án mới xong; mỗi nhánh chia tiếp đến khi một mục làm được trong khoảng một ngày. Số trong ngoặc là ngày làm trong kế hoạch 14 ngày (23/12/2026 → 05/01/2027).

![Sơ đồ top-down của dự án](so-do.png)

Bản vector: [so-do.svg](so-do.svg) · dàn ý dạng chữ: [so-do.md](so-do.md)

## Cách chia

Trong quản lý dự án, cách chia này gọi là WBS (Work Breakdown Structure, cấu trúc phân rã công việc):

- Gốc là kết quả cuối cùng của dự án; chia dần từ lớn xuống nhỏ.
- Quy tắc 100%: các nhánh con cộng lại đủ toàn bộ việc của nhánh cha, không thiếu, không thừa.
- Các nhánh không trùng nhau; mỗi mục đặt tên theo kết quả làm ra.
- Dừng chia khi một mục làm xong và kiểm tra được trong khoảng một ngày.

Nguồn: [Wikipedia: Work breakdown structure](https://en.wikipedia.org/wiki/Work_breakdown_structure) · [PMI: Developing and elaborating effective work breakdown structures](https://www.pmi.org/learning/library/developing-elaborating-work-breakdown-structures-7241) · [Project-Management.com: WBS top-down or bottom-up](https://project-management.com/work-breakdown-structure-wbs-top-down-or-bottom-up)

## 9 nhánh

| # | Nhánh | Gồm | Ngày |
|---|---|---|---|
| 1 | ★ Phỏng vấn người dùng thực tế | dữ liệu phỏng vấn có sẵn, người cần hỏi thêm, kịch bản, ghi chép, tổng hợp, cho người dùng thật thử app | 2, 2–5, 6, 13 |
| 2 | Yêu cầu | use case, user story theo INVEST, yêu cầu chức năng, Information Architecture | 2 |
| 3 | Thiết kế hệ thống | kiến trúc, sơ đồ C4/sequence/state, cơ sở dữ liệu, API | 2 → 13 |
| 4 | Chức năng | 9 chức năng theo luồng xin nghỉ → duyệt → gợi ý người dạy thay → phân công | 4 → 12 |
| 5 | Web và app | giao diện ưu tiên điện thoại, PWA, số trên biểu tượng, app Android | 5, 11, 12 |
| 6 | Chất lượng code | clean code, SOLID, 10 design pattern × 3 output, kiểm thử | 3 → 13 |
| 7 | Triển khai và vận hành | Docker, CI/CD, Render + Neon, sao lưu, phát hành | 3, 9, 12, 14 |
| 8 | Bàn giao | README, demo, thuyết trình | 13, 14 |
| 9 | Quản lý dự án | kế hoạch 14 ngày, issue và PR mỗi ngày | 1 → 14 |

Đường nét đứt: Phỏng vấn → Yêu cầu → Thiết kế → Chức năng. Kết quả của nhánh trước là đầu vào của nhánh sau.

Code và kế hoạch chi tiết của dự án nằm ở repo `He-Thong-Dieu-Phoi-Day-Thay-Individual-Project` cùng tài khoản.

## Vẽ lại sơ đồ

Sửa cây `TREE` trong `ve_so_do.py`, rồi chạy:

```bash
python -m pip install pillow   # đo cỡ chữ cho đúng; không có thì script ước lượng
python ve_so_do.py             # ra so-do.svg, so-do.md và in kích thước ảnh
```

Ảnh PNG: chụp `so-do.svg` bằng Chrome hoặc Edge ở chế độ headless, ví dụ `msedge --headless=new --window-size=<rộng>,<cao> --force-device-scale-factor=1.5 --screenshot=so-do.png so-do.svg` (rộng và cao lấy từ dòng script in ra).
