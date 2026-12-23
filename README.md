# Sơ đồ top-down: Hệ Thống Điều Phối Dạy Thay

Sơ đồ chia dự án **Hệ Thống Điều Phối Dạy Thay** (web app cho trường phổ thông cấp 1–3) theo cách top-down. Gốc là dự án; các nhánh là những phần phải xong thì dự án mới xong; mỗi nhánh chia tiếp đến khi một mục làm được trong khoảng một ngày. Số trong ngoặc là ngày làm trong kế hoạch 14 ngày (23/12/2026 → 05/01/2027). Mỗi mục có mã (vd 2.2.1); kế hoạch và issue của repo chính ghi mã mục của từng ngày.

![Sơ đồ top-down của dự án](so-do.png)

Bản vector: [so-do.svg](so-do.svg) · dàn ý dạng chữ: [so-do.md](so-do.md)

## Cách chia

Trong quản lý dự án, cách chia này gọi là WBS (Work Breakdown Structure, cấu trúc phân rã công việc):

- Gốc là kết quả cuối cùng của dự án; chia dần từ lớn xuống nhỏ.
- Quy tắc 100%: các nhánh con cộng lại đủ toàn bộ việc của nhánh cha, không thiếu, không thừa.
- Các nhánh không trùng nhau; mỗi mục đặt tên theo kết quả làm ra.
- Dừng chia khi một mục làm xong và kiểm tra được trong khoảng một ngày.

Nguồn: [Wikipedia: Work breakdown structure](https://en.wikipedia.org/wiki/Work_breakdown_structure) · [PMI: Developing and elaborating effective work breakdown structures](https://www.pmi.org/learning/library/developing-elaborating-work-breakdown-structures-7241) · [Project-Management.com: WBS top-down or bottom-up](https://project-management.com/work-breakdown-structure-wbs-top-down-or-bottom-up)

## 8 nhánh

| Mã | Nhánh | Gồm | Ngày |
|---|---|---|---|
| 1 | Yêu cầu (Requirement Engineering) | use case, user story theo INVEST, yêu cầu chức năng, Information Architecture | 2 |
| 2 | Thiết kế hệ thống | kiến trúc, sơ đồ C4/sequence/state, cơ sở dữ liệu, API | 2 → 13 |
| 3 | Chức năng | 9 chức năng theo luồng xin nghỉ → duyệt → gợi ý người dạy thay → phân công | 4 → 12 |
| 4 | Web và app | giao diện ưu tiên điện thoại, PWA, số trên biểu tượng, app Android | 5 → 12 |
| 5 | Chất lượng code | clean code, SOLID, 10 design pattern × 3 output, kiểm thử | 3 → 14 |
| 6 | Triển khai và vận hành | Docker, CI/CD, Render + Neon, health check, sao lưu, phát hành | 3, 9, 12, 14 |
| 7 | Bàn giao | README, demo, thuyết trình | 13, 14 |
| 8 | Quản lý dự án | kế hoạch 14 ngày, issue và PR mỗi ngày | 1 → 14 |

Đường nét đứt: Yêu cầu → Thiết kế hệ thống → Chức năng. Kết quả của nhánh trước là đầu vào của nhánh sau.

Code và kế hoạch chi tiết của dự án nằm ở repo `He-Thong-Dieu-Phoi-Day-Thay-Individual-Project` cùng tài khoản.

## Vẽ lại sơ đồ

Sửa cây `TREE` trong `ve_so_do.py`, rồi chạy. Mã mục đánh theo vị trí: chèn một mục vào giữa nhánh thì mã của các mục sau nó đổi theo, nên thêm mục mới vào cuối nhánh.

```bash
python -m pip install pillow   # đo cỡ chữ cho đúng; không có thì script ước lượng
python ve_so_do.py             # ra so-do.svg, so-do.md; in kích thước ảnh, cây chữ và mã mục theo ngày
```

Ảnh PNG: chụp `so-do.svg` bằng Chrome hoặc Edge ở chế độ headless, ví dụ `msedge --headless=new --window-size=<rộng>,<cao> --force-device-scale-factor=1.5 --screenshot=so-do.png so-do.svg` (rộng và cao lấy từ dòng script in ra).
