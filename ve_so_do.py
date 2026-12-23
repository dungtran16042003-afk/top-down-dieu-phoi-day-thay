"""Vẽ sơ đồ top-down của dự án, kiểu mind map logic chart.

Chạy: python ve_so_do.py
Kết quả: so-do.svg (sơ đồ), so-do.md (dàn ý, nhập được vào công cụ mind map);
in ra cây chữ và bảng mã mục theo ngày.
Thêm nhánh mã 0 từ một file khác: python ve_so_do.py <file nhánh> <thư mục ra>
(ra <thư mục ra>/so-do-day-du.svg, .md).
Sửa sơ đồ: sửa TREE bên dưới rồi chạy lại. Mã mục (vd 2.2.1) tự đánh theo vị trí.
"""
import ast
import functools
import html
import pathlib
import re
import sys

# (nhãn, [con]). Số trong ngoặc là ngày làm trong kế hoạch 14 ngày.
TREE = ("Hệ Thống Điều Phối Dạy Thay\ncấp 1–3 · 14 ngày", [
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
            ("Sequence: xin nghỉ, duyệt, phân công, thông báo (6, 7, 9, 11)", []),
            ("State: đơn nghỉ (6), tiết dạy thay (9)", []),
        ]),
        ("Cơ sở dữ liệu", [
            ("ERD, chuẩn hóa 3NF (2, 4)", []),
            ("Phi chuẩn hóa: bảng đếm tiết dạy thay (8)", []),
            ("Star schema cho báo cáo (10)", []),
        ]),
        ("API: OpenAPI, quy ước lỗi (3 → 13)", []),
    ]),
    ("Chức năng", [
        ("Dữ liệu trường liên cấp, thời khóa biểu (4)", []),
        ("Đăng nhập, phân quyền theo vai trò (5)", []),
        ("Đơn xin nghỉ (6)", []),
        ("Duyệt đơn, sinh tiết cần dạy thay (7)", []),
        ("Gợi ý người dạy thay theo cấp (8)", []),
        ("Phân công, xác nhận, xin miễn, dạy bù (9)", []),
        ("Thông báo: trong app (7), thông báo đẩy (11)", []),
        ("Nhật ký (7, 10), báo cáo (10)", []),
        ("Trợ lý soạn đơn, tùy chọn (12)", []),
    ]),
    ("Web và app", [
        ("Giao diện ưu tiên điện thoại (5 → 12)", []),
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
        ("Docker, CI/CD trên GitHub Actions (3, 12)", []),
        ("Cloud: Render + Neon (3, 12)", []),
        ("Health check (3), sao lưu, log (12)", []),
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
LINKS = [("0", "1"), ("1", "2"), ("2", "3")]  # nét đứt "dẫn tới" giữa các nhánh cấp 1, theo mã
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
    def __init__(self, label, kids, level, code="", first=1):
        self.label, self.level, self.code = label, level, code
        self.branch = int(code.split(".")[0]) if code else 0  # mã nhánh cấp 1 = chỉ số màu
        self.kids = [Node(k[0], k[1], level + 1, f"{code}.{i + 1}" if code else str(i + first))
                     for i, k in enumerate(kids)]
        size, bold, px, py = STYLE.get(level, DEEP)
        if label in SPECIAL:
            px, py = 10, 5  # ô có viền cần đệm như ô cấp 2
        self.size, self.bold, self.px, self.py = size, bold, px, py
        self.lines = (f"{code} {label}" if code else label).split("\n")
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
        body = html.escape(line)
        if i == 0 and n.code:
            body = f'<tspan fill-opacity="0.55">{n.code}</tspan>{body[len(n.code):]}'
        out.append(f'<text x="{n.x + n.px:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight if i == 0 else 400}" '
                   f'fill="{color}" dominant-baseline="central">{body}</text>')
    return out


def svg(root):
    m = 36
    root.place(m, m)
    nodes = list(root.walk())
    width = max(n.x + n.w for n in nodes) + m
    legend = ["(n) = ngày làm trong kế hoạch 14 ngày · mã mục (vd 2.2.1) dùng trong kế hoạch và issue",
              "Nét đứt = dẫn tới: làm trước, kết quả dùng cho nhánh sau",
              *(["★ = quan trọng nhất"] if any("★" in k.label for k in root.kids) else []),
              "Chia theo cách top-down (WBS): gốc là dự án, nhánh con phủ đủ việc của nhánh cha"]
    height = root.band + 2 * m + 24 * len(legend) + 16
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
           f'viewBox="0 0 {width:.0f} {height:.0f}" font-family="Segoe UI, Helvetica, Arial, sans-serif">',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
           f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{LINK}"/></marker></defs>',
           '<rect width="100%" height="100%" fill="#FFFFFF"/>']
    connectors(root, out)
    by_code = {k.code: k for k in root.kids}
    for a, b in LINKS:
        if a not in by_code or b not in by_code:
            continue
        s, t = by_code[a], by_code[b]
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
    label = (f"{node.code} " if node.code else "") + node.label.replace("\n", " · ")
    head = [f"# {label}"] if depth == 0 else [f"{'  ' * (depth - 1)}- {label}"]
    return head + [line for k in node.kids for line in outline(k, depth + 1)]


def text_tree(node, prefix="", last=True, depth=0):
    label = (f"{node.code} " if node.code else "") + node.label.replace("\n", " · ")
    lines = [label] if depth == 0 else [prefix + ("└── " if last else "├── ") + label]
    child_prefix = "" if depth == 0 else prefix + ("    " if last else "│   ")
    for i, k in enumerate(node.kids):
        lines += text_tree(k, child_prefix, i == len(node.kids) - 1, depth + 1)
    return lines


def days_of(label):
    """Ngày ghi trong ngoặc: (2), (2, 4), (2–5), (4 → 13); (5 →) là từ ngày 5 tới 14."""
    days = set()
    for group in re.findall(r"\(([\d\s,–→]+)\)", label):
        for part in group.split(","):
            m = re.fullmatch(r"\s*(\d+)\s*(?:([–→])\s*(\d*))?\s*", part)
            a, b = int(m[1]), m[3]
            days |= set(range(a, (int(b) if b else 14) + 1)) if m[2] else {a}
    return days


assert days_of("a (5 → 13)") == set(range(5, 14)) and days_of("b (5 →)") == set(range(5, 15))
assert days_of("c (2, 4)") == {2, 4} and days_of("d (2–5)") == {2, 3, 4, 5} and days_of("e (9), f (14)") == {9, 14}
assert not days_of("g (ít nhất 6)") and not days_of("h (HT, PHT)")


def day_index(root):
    idx = {}
    for n in root.walk():
        for d in days_of(n.label):
            idx.setdefault(d, []).append(n.code)
    return dict(sorted(idx.items()))


if __name__ == "__main__":
    here = pathlib.Path(__file__).parent
    extra = []
    if len(sys.argv) > 2:  # file nhánh: một tuple (nhãn, [con]); dòng bắt đầu bằng # là chú thích
        src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
        extra = [ast.literal_eval("\n".join(s for s in src if not s.lstrip().startswith("#")))]
    out_dir, stem = (pathlib.Path(sys.argv[2]), "so-do-day-du") if extra else (here, "so-do")
    root = Node(TREE[0], extra + TREE[1], 0, "", 0 if extra else 1)
    assert max(k.branch for k in root.kids) < len(COLORS), "mỗi nhánh cấp 1 cần một màu"
    content, w, h = svg(root)
    (out_dir / f"{stem}.svg").write_text(content, encoding="utf-8", newline="\n")
    (out_dir / f"{stem}.md").write_text("\n".join(outline(root)) + "\n", encoding="utf-8", newline="\n")
    print(f"{stem}.svg {w:.0f}x{h:.0f}, {sum(1 for _ in root.walk())} nút")
    print("\n".join(text_tree(root)))
    for d, codes in day_index(root).items():
        print(f"Ngày {d}: {', '.join(codes)}")
