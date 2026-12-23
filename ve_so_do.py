"""Vẽ sơ đồ top-down của dự án, kiểu mind map logic chart.

Chạy: python ve_so_do.py
Kết quả: so-do.svg (sơ đồ), so-do.md (dàn ý, nhập được vào công cụ mind map), cây chữ in ra màn hình.
Sửa sơ đồ: sửa TREE bên dưới rồi chạy lại.
"""
import functools
import html
import pathlib

# (nhãn, [con]). Số trong ngoặc là ngày làm trong kế hoạch 14 ngày.
TREE = ("Hệ thống điều phối dạy thay\ncấp 1–3 · 14 ngày", [
    ("★ Phỏng vấn người dùng thực tế", [
        ("Dữ liệu có sẵn: phỏng vấn 18/11/2026 của dự án cũ (2)", []),
        ("Người cần hỏi (ít nhất 6)", [
            ("Giáo viên Tiểu học, THCS, THPT", []),
            ("Tổ trưởng chuyên môn", []),
            ("Ban giám hiệu (HT, PHT)", []),
        ]),
        ("Kịch bản phỏng vấn, phiếu khảo sát (2)", []),
        ("Ghi chép phỏng vấn, ẩn danh (2–5)", []),
        ("Tổng hợp: cách làm hiện nay, khó khăn, quy tắc từng cấp (6)", []),
        ("Kết quả cho người dùng thật thử app (13)", []),
    ]),
    ("Yêu cầu (Requirement Engineering)", [
        ("Use case: 5 vai trò (2)", []),
        ("User story theo INVEST, tiêu chí chấp nhận (2)", []),
        ("Yêu cầu chức năng FR-01 → FR-18, phi chức năng (2)", []),
        ("Information Architecture, 6 màn hình (2)", []),
    ]),
    ("Thiết kế hệ thống", [
        ("Kiến trúc: modular monolith, n-tier, Clean Architecture (2–3)", []),
        ("Sơ đồ kiến trúc", [
            ("C4: Context, Container (2) · Component (5) · Class (8)", []),
            ("Sequence: xin nghỉ, duyệt, phân công, thông báo (6–11)", []),
            ("State: đơn nghỉ (6), tiết dạy thay (9)", []),
        ]),
        ("Cơ sở dữ liệu", [
            ("ERD, chuẩn hóa 3NF (2, 4)", []),
            ("Phi chuẩn hóa: bảng đếm tiết dạy thay (8)", []),
            ("Star schema cho báo cáo (10)", []),
        ]),
        ("API: OpenAPI, quy ước lỗi (4 → 13)", []),
    ]),
    ("Chức năng", [
        ("Dữ liệu trường liên cấp, thời khóa biểu (4)", []),
        ("Đăng nhập, phân quyền theo vai trò (5)", []),
        ("Đơn xin nghỉ (6)", []),
        ("Duyệt đơn, sinh tiết cần dạy thay (7)", []),
        ("Gợi ý người dạy thay theo cấp (8)", []),
        ("Phân công, xác nhận, xin miễn, dạy bù (9)", []),
        ("Thông báo: trong app (7), thông báo đẩy (11)", []),
        ("Báo cáo, nhật ký (10)", []),
        ("Trợ lý soạn đơn, tùy chọn (12)", []),
    ]),
    ("Web và app", [
        ("Giao diện ưu tiên điện thoại (5 →)", []),
        ("Cài lên màn hình chính: PWA (5)", []),
        ("Số trên biểu tượng app (11)", []),
        ("App Android: file APK (12)", []),
    ]),
    ("Chất lượng code", [
        ("Clean code: ruff, mypy strict (3 →)", []),
        ("SOLID (5 → 13)", []),
        ("10 design pattern (3 → 12)", [
            ("1 pattern = 3 output", [
                ("Ví dụ thực tế, unit test, code mẫu", []),
                ("Ví dụ trong framework", []),
                ("Bài tập nâng cao", []),
            ]),
        ]),
        ("Kiểm thử: unit, tích hợp, API, e2e (3 → 13)", []),
    ]),
    ("Triển khai và vận hành", [
        ("Docker, CI/CD trên GitHub Actions (3)", []),
        ("Cloud: Render + Neon (3, 12)", []),
        ("Sao lưu, health check, log (12)", []),
        ("Phát hành v0.1.0 (9), v1.0.0 (14)", []),
    ]),
    ("Bàn giao", [
        ("README, tài liệu khớp code (13)", []),
        ("Demo: kịch bản, slide, video dự phòng (13)", []),
        ("Thuyết trình, hỏi đáp (14)", []),
    ]),
    ("Quản lý dự án", [
        ("Kế hoạch 14 ngày (1)", []),
        ("Repo, issue theo ngày, mỗi ngày 1 PR (1 → 14)", []),
    ]),
])
LINKS = [(0, 1), (1, 2), (2, 3)]  # nét đứt "dẫn tới" giữa các nhánh cấp 1 (chỉ số từ 0)
SPECIAL = {"1 pattern = 3 output"}  # viền xanh như ô "1 design pattern yêu cầu 3 output" của mentor
COLORS = [  # (màu nhánh, màu nhạt cho ô cấp 2)
    ("#FFB454", "#FFF1DD"), ("#6FD0F7", "#E3F6FD"), ("#85E0D6", "#E4F7F4"),
    ("#9BDB7A", "#EDF8E6"), ("#C3A6F2", "#F2ECFC"), ("#F5A3C7", "#FDEBF3"),
    ("#F2D45C", "#FCF6DA"), ("#F59C8B", "#FDECE8"), ("#A9B8D6", "#EEF1F8"),
]
STYLE = {0: (24, True, 22, 14), 1: (19, True, 16, 10), 2: (16, False, 12, 6)}  # cỡ chữ, đậm, đệm ngang, đệm dọc
DEEP = (15, False, 4, 3)
HGAP = {0: 90, 1: 48, 2: 42}
DARK, ROOT_FILL, LINK = "#17324D", "#2D3A4A", "#8A96A3"


@functools.cache
def _font(bold, size):
    try:
        from PIL import ImageFont
        return ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if bold else "segoeui.ttf"), size)
    except (ImportError, OSError):
        return None


def text_width(s, bold, size):
    f = _font(bold, size)
    return f.getlength(s) if f else len(s) * size * 0.56  # shortcut: ước lượng khi không có Pillow/Segoe UI


class Node:
    def __init__(self, label, kids, level, branch):
        self.label, self.level, self.branch = label, level, branch
        self.kids = [Node(k[0], k[1], level + 1, branch if level else i) for i, k in enumerate(kids)]
        size, bold, px, py = STYLE.get(level, DEEP)
        if label in SPECIAL:
            px, py = 10, 5  # ô có viền cần đệm như ô cấp 2
        self.size, self.bold, self.px, self.py = size, bold, px, py
        self.lines = label.split("\n")
        self.lh = size * 1.35
        self.w = max(text_width(s, bold, size) for s in self.lines) + 2 * px
        self.h = len(self.lines) * self.lh + 2 * py
        gap = 26 if level == 0 else 8
        kids_h = sum(k.band for k in self.kids) + gap * max(len(self.kids) - 1, 0)
        self.band, self.gap, self.kids_h = max(self.h, kids_h), gap, kids_h

    def place(self, x, top):
        self.x = x
        y = top + (self.band - self.kids_h) / 2
        for k in self.kids:
            k.place(x + self.w + HGAP.get(self.level, 34), y)
            y += k.band + self.gap
        self.cy = (self.kids[0].cy + self.kids[-1].cy) / 2 if self.kids else top + self.band / 2
        self.y = self.cy - self.h / 2

    def walk(self):
        yield self
        for k in self.kids:
            yield from k.walk()


def connectors(n, out):
    if not n.kids:
        return
    px, py = n.x + n.w, n.cy
    for k in n.kids:
        color = COLORS[k.branch][0]
        if n.level == 0:  # gốc → nhánh: đường cong
            d = f"M{px:.1f},{py:.1f} C{px + 45:.1f},{py:.1f} {k.x - 45:.1f},{k.cy:.1f} {k.x:.1f},{k.cy:.1f}"
            out.append(f'<path d="{d}" stroke="{color}" stroke-width="3" fill="none"/>')
        else:  # các cấp sau: đường ngoặc bo góc
            sx, dy, r = px + HGAP.get(n.level, 34) / 2, k.cy - py, 8
            if abs(dy) < 1:
                d = f"M{px:.1f},{py:.1f} H{k.x:.1f}"
            else:
                s = 1 if dy > 0 else -1
                rr = min(r, abs(dy))
                d = (f"M{px:.1f},{py:.1f} H{sx:.1f} V{k.cy - s * rr:.1f} "
                     f"Q{sx:.1f},{k.cy:.1f} {sx + rr:.1f},{k.cy:.1f} H{k.x:.1f}")
            out.append(f'<path d="{d}" stroke="{color}" stroke-width="{2 if n.level == 1 else 1.6}" fill="none"/>')
        connectors(k, out)


def box(n):
    out = []
    if n.level == 0:
        fill, stroke, color = ROOT_FILL, "none", "#FFFFFF"
    elif n.label in SPECIAL:
        fill, stroke, color = "#FFFFFF", "#2BB5F5", DARK
    elif n.level == 1:
        fill, stroke, color = COLORS[n.branch][0], "none", DARK
    elif n.level == 2:
        fill, stroke, color = COLORS[n.branch][1], "none", DARK
    else:
        fill, stroke, color = "none", "none", DARK
    if fill != "none" or stroke != "none":
        sw = 2 if stroke != "none" else 0
        out.append(f'<rect x="{n.x:.1f}" y="{n.y:.1f}" width="{n.w:.1f}" height="{n.h:.1f}" rx="8" '
                   f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    weight = "700" if n.bold else "400"
    for i, line in enumerate(n.lines):
        size = n.size if i == 0 else n.size - 6  # dòng phụ của gốc nhỏ hơn
        y = n.y + n.py + n.lh * (i + 0.5)
        out.append(f'<text x="{n.x + n.px:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight if i == 0 else 400}" '
                   f'fill="{color}" dominant-baseline="central">{html.escape(line)}</text>')
    return out


def svg(root):
    m = 36
    root.place(m, m)
    nodes = list(root.walk())
    width = max(n.x + n.w for n in nodes) + m
    legend = ["(n) = ngày làm trong kế hoạch 14 ngày", "Nét đứt = dẫn tới: làm trước, kết quả dùng cho nhánh sau",
              "★ = quan trọng nhất", "Chia theo cách top-down (WBS): gốc là dự án, nhánh con phủ đủ việc của nhánh cha"]
    height = root.band + 2 * m + 24 * len(legend) + 16
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
           f'viewBox="0 0 {width:.0f} {height:.0f}" font-family="Segoe UI, Helvetica, Arial, sans-serif">',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
           f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{LINK}"/></marker></defs>',
           '<rect width="100%" height="100%" fill="#FFFFFF"/>']
    connectors(root, out)
    for a, b in LINKS:
        s, t = root.kids[a], root.kids[b]
        x1, y1, x2, y2 = s.x + 26, s.y + s.h, t.x + 26, t.y
        d = f"M{x1:.1f},{y1:.1f} C{x1 - 30:.1f},{y1 + (y2 - y1) / 3:.1f} {x2 - 30:.1f},{y2 - (y2 - y1) / 3:.1f} {x2:.1f},{y2 - 2:.1f}"
        out.append(f'<path d="{d}" stroke="{LINK}" stroke-width="1.8" stroke-dasharray="7 5" fill="none" marker-end="url(#arrow)"/>')
    for n in nodes:
        out += box(n)
    for i, line in enumerate(legend):
        out.append(f'<text x="{m}" y="{root.band + 2 * m + 24 * i:.0f}" font-size="14" fill="#5B6B7A">{html.escape(line)}</text>')
    out.append("</svg>")
    return "\n".join(out), width, height


def outline(node, depth=0):
    label = node.label.replace("\n", " · ")
    head = [f"# {label}"] if depth == 0 else [f"{'  ' * (depth - 1)}- {label}"]
    return head + [line for k in node.kids for line in outline(k, depth + 1)]


def text_tree(node, prefix="", last=True, depth=0, index=0):
    label = node.label.replace("\n", " · ")
    if depth == 0:
        lines = [label]
    else:
        num = f"{index + 1}. " if depth == 1 else ""
        lines = [prefix + ("└── " if last else "├── ") + num + label]
    child_prefix = "" if depth == 0 else prefix + ("    " if last else "│   ")
    for i, k in enumerate(node.kids):
        lines += text_tree(k, child_prefix, i == len(node.kids) - 1, depth + 1, i)
    return lines


if __name__ == "__main__":
    here = pathlib.Path(__file__).parent
    root = Node(TREE[0], TREE[1], 0, 0)
    assert len(root.kids) == len(COLORS), "mỗi nhánh cấp 1 cần một màu"
    content, w, h = svg(root)
    (here / "so-do.svg").write_text(content, encoding="utf-8", newline="\n")
    (here / "so-do.md").write_text("\n".join(outline(root)) + "\n", encoding="utf-8", newline="\n")
    print(f"so-do.svg {w:.0f}x{h:.0f}, {sum(1 for _ in root.walk())} nút")
    print("\n".join(text_tree(root)))
