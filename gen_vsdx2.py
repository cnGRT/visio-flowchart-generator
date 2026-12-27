# -*- coding: utf-8 -*-
"""以真实 Visio 生成的样例 vsdx 为底版，替换 page1.xml 生成两张流程图。"""
import os, html, zipfile, shutil

WS = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(WS, "实验2-流程图")
SAMPLE = os.environ.get("VSDX_SAMPLE", os.path.join(WS, "sample.vsdx"))
os.makedirs(OUT, exist_ok=True)

BLUE  = dict(fill="#E6F1FB", line="#185FA5", text="#0C447C")
AMBER = dict(fill="#FAEEDA", line="#854F0B", text="#633806")
GRAY  = dict(fill="#F1EFE8", line="#5F5E5A",  text="#2C2C2A")
EDGE, LBL = "#888780", "#5F5E5A"
CX = 4.25
PT10, PT9 = 0.1388888888888889, 0.125

def esc(s): return html.escape(s, quote=True)

def cell(n, v, f=None):
    return "<Cell N='%s' V='%s'%s/>" % (n, v, (" F='%s'" % f) if f else "")

def num(v): return ("%.6f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)

def char_sec(size, color):
    return ("<Section N='Character'><Row IX='0'><Cell N='Size' V='%s'/>"
            "<Cell N='Color' V='%s'/></Row></Section>" % (num(size), color))

def para_sec():
    return "<Section N='Paragraph'><Row IX='0'><Cell N='HorzAlign' V='1'/></Row></Section>"

def shape(sid, cx, cy, w, h, text, geom, extra_cells, char=PT10,
          fill=None, line=None, fpat=None):
    cells = [
        cell("PinX", num(cx)), cell("PinY", num(cy)),
        cell("Width", num(w)), cell("Height", num(h)),
        cell("LocPinX", num(w/2), "Width*0.5"), cell("LocPinY", num(h/2), "Height*0.5"),
        cell("Angle", "0"), cell("FlipX", "0"), cell("FlipY", "0"), cell("ResizeMode", "0"),
    ]
    if fill:  cells.append(cell("FillForegnd", fill))
    if fpat is not None: cells.append(cell("FillPattern", fpat))
    if line:  cells.append(cell("LineColor", line))
    cells.append(cell("LineWeight", "0.01"))
    cells += extra_cells
    cells.append(cell("VerticalAlign", "1"))
    rows = []
    for i, (t, d) in enumerate(geom, start=1):
        r = "<Row T='%s' IX='%d'>" % (t, i)
        for n, v, f in d:
            r += cell(n, num(v), f)
        r += "</Row>"
        rows.append(r)
    geo = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='0'/><Cell N='NoLine' V='0'/>"
           "<Cell N='NoShow' V='0'/><Cell N='NoSnap' V='0'/><Cell N='NoQuickDrag' V='0'/>"
           + "".join(rows) + "</Section>")
    txt = "<Text>%s</Text>" % esc(text) if text else ""
    return ("<Shape ID='%d' Type='Shape' LineStyle='3' FillStyle='3' TextStyle='3'>%s%s%s%s%s</Shape>"
            % (sid, "".join(cells), geo, char_sec(char, text_color(fill, line, tcol_default(sid))), para_sec(), txt))

def tcol_default(sid):
    return "#000000"

# 简化：直接给每个绘制函数传完整样式
def rect(sid, cx, cy, w, h, text, st=BLUE, char=PT10):
    geom = [("RelMoveTo", [("X", 0, None), ("Y", 0, None)]),
            ("RelLineTo", [("X", 1, "Width*1"), ("Y", 0, None)]),
            ("RelLineTo", [("X", 1, None), ("Y", 1, "Height*1")]),
            ("RelLineTo", [("X", 0, "Width*0"), ("Y", 1, None)]),
            ("RelLineTo", [("X", 0, None), ("Y", 0, "Height*0")])]
    extra = [cell("Rounding", "0.06")]
    return shape(sid, cx, cy, w, h, text, geom, extra, char,
                 fill=st["fill"], line=st["line"], tcol=st["text"])

def shape(sid, cx, cy, w, h, text, geom, extra_cells, char, fill, line, tcol):
    cells = [
        cell("PinX", num(cx)), cell("PinY", num(cy)),
        cell("Width", num(w)), cell("Height", num(h)),
        cell("LocPinX", num(w/2), "Width*0.5"), cell("LocPinY", num(h/2), "Height*0.5"),
        cell("Angle", "0"), cell("FlipX", "0"), cell("FlipY", "0"), cell("ResizeMode", "0"),
        cell("FillForegnd", fill), cell("FillBkgnd", "#FFFFFF"), cell("FillPattern", "1"),
        cell("LineColor", line), cell("LineWeight", "0.01"),
        cell("VerticalAlign", "1"),
    ] + extra_cells
    rows = []
    for i, (t, d) in enumerate(geom, start=1):
        r = "<Row T='%s' IX='%d'>" % (t, i)
        for n, v, f in d:
            r += cell(n, num(v), f)
        r += "</Row>"
        rows.append(r)
    geo = ("<Section N='Geometry' IX='0'><Cell N='NoFill' V='0'/><Cell N='NoLine' V='0'/>"
           "<Cell N='NoShow' V='0'/><Cell N='NoSnap' V='0'/><Cell N='NoQuickDrag' V='0'/>"
           + "".join(rows) + "</Section>")
    txt = "<Text>%s</Text>" % esc(text) if text else ""
    return ("<Shape ID='%d' Type='Shape' LineStyle='3' FillStyle='3' TextStyle='3'>%s%s%s%s%s</Shape>"
            % (sid, "".join(cells), geo, char_sec(char, tcol), para_sec(), txt))

def rect(sid, cx, cy, w, h, text, st=BLUE, char=PT10):
    geom = [("RelMoveTo", [("X", 0, None), ("Y", 0, None)]),
            ("RelLineTo", [("X", 1, "Width*1"), ("Y", 0, None)]),
            ("RelLineTo", [("X", 1, None), ("Y", 1, "Height*1")]),
            ("RelLineTo", [("X", 0, "Width*0"), ("Y", 1, None)]),
            ("RelLineTo", [("X", 0, None), ("Y", 0, "Height*0")])]
    return shape(sid, cx, cy, w, h, text, geom, [cell("Rounding", "0.06")], char,
                 st["fill"], st["line"], st["text"])

def diamond(sid, cx, cy, w, h, text):
    geom = [("RelMoveTo", [("X", 0.5, "Width*0.5"), ("Y", 1, "Height*1")]),
            ("RelLineTo", [("X", 1, "Width*1"), ("Y", 0.5, "Height*0.5")]),
            ("RelLineTo", [("X", 0.5, "Width*0.5"), ("Y", 0, "Height*0")]),
            ("RelLineTo", [("X", 0, "Width*0"), ("Y", 0.5, "Height*0.5")]),
            ("RelLineTo", [("X", 0.5, None), ("Y", 1, None)])]
    return shape(sid, cx, cy, w, h, text, geom, [], PT10,
                 AMBER["fill"], AMBER["line"], AMBER["text"])

def oval(sid, cx, cy, w, h, text):
    geom = [("Ellipse", [("X", 0, "Width*0"), ("Y", h/2, "Height*0.5"),
                         ("A", w, "Width*1"), ("B", h/2, "Height*0.5"),
                         ("C", w/2, "Width*0.5"), ("D", h, "Height*1")])]
    return shape(sid, cx, cy, w, h, text, geom, [], PT10,
                 GRAY["fill"], GRAY["line"], GRAY["text"])

def line_shape(sid, pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = max(x1 - x0, 0.0), max(y1 - y0, 0.0)
    geom = []
    for i, (px, py) in enumerate(pts):
        t = "MoveTo" if i == 0 else "LineTo"
        geom.append((t, [("X", px - x0, ("Width*%g" % ((px-x0)/w)) if w > 0 else None),
                         ("Y", py - y0, ("Height*%g" % ((py-y0)/h)) if h > 0 else None)]))
    extra = [cell("BeginX", num(pts[0][0])), cell("BeginY", num(pts[0][1])),
             cell("EndX", num(pts[-1][0])), cell("EndY", num(pts[-1][1])),
             cell("EndArrow", "4"), cell("EndArrowSize", "2"),
             cell("LineColor", EDGE), cell("LineWeight", "0.01")]
    return shape(sid, (x0+x1)/2, (y0+y1)/2, max(w, 0.0001), max(h, 0.0001), "",
                 geom, extra, PT9, "#FFFFFF", EDGE, LBL)

def label(sid, x, y, text):
    geom = [("MoveTo", [("X", 0, None), ("Y", 0, None)]),
            ("LineTo", [("X", 0.4, None), ("Y", 0.18, None)])]
    return shape(sid, x, y, 0.4, 0.18, text, geom,
                 [cell("LinePattern", "0"), cell("FillPattern", "0")], PT9,
                 "#FFFFFF", LBL, LBL)

def note(sid, x, y, text):
    geom = [("MoveTo", [("X", 0, None), ("Y", 0, None)]),
            ("LineTo", [("X", 5.0, None), ("Y", 0.2, None)])]
    return shape(sid, x, y, 5.0, 0.2, text, geom,
                 [cell("LinePattern", "0"), cell("FillPattern", "0")], PT9,
                 "#FFFFFF", LBL, LBL)

def page1_xml(shapes):
    return ("<?xml version='1.0' encoding='utf-8' ?>\n"
            "<PageContents xmlns='http://schemas.microsoft.com/office/visio/2012/main' "
            "xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships' xml:space='preserve'>"
            "<Shapes>" + "".join(shapes) + "</Shapes></PageContents>")

def make(path, shapes):
    src = zipfile.ZipFile(SAMPLE)
    new = zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED)
    for item in src.infolist():
        if item.filename == "visio/pages/page1.xml":
            new.writestr(item, page1_xml(shapes))
        else:
            new.writestr(item, src.read(item.filename))
    new.close()
    print("written:", path)

# ---------- 图1：原码一位乘法 ----------
S, i = [], 1
def add(s):
    global i
    S.append(s); i += 1

add(oval(i, CX, 10.45, 1.1, 0.42, "开始"))
add(rect(i, CX, 9.68, 3.4, 0.44, "输入 X、Y（各 1 位符号位 + 4 位数值位）"))
add(rect(i, CX, 8.92, 3.6, 0.44, "符号：Ps ← Xs ⊕ Ys；数值：取 |X|、|Y|"))
add(rect(i, CX, 8.24, 3.2, 0.44, "P ← 0，i ← 1（从乘数最低位开始）"))
add(diamond(i, CX, 7.15, 2.3, 0.9, "Yi = 1？"))
add(rect(i, 6.55, 7.15, 2.0, 0.44, "P ← P + |X|"))
add(rect(i, CX, 5.98, 1.9, 0.44, "P ← P + 0"))
add(rect(i, CX, 5.18, 2.6, 0.44, "P 逻辑右移 1 位"))
add(rect(i, CX, 4.48, 1.9, 0.44, "i ← i + 1"))
add(diamond(i, CX, 3.42, 2.1, 0.9, "i ≤ n？"))
add(rect(i, CX, 2.42, 3.2, 0.44, "积 ← Ps . P（拼接符号位）"))
add(rect(i, CX, 1.74, 2.2, 0.44, "输出 X · Y"))
add(oval(i, CX, 1.08, 1.1, 0.42, "结束"))
add(line_shape(i, [(CX, 10.24), (CX, 9.90)]))
add(line_shape(i, [(CX, 9.46), (CX, 9.14)]))
add(line_shape(i, [(CX, 8.70), (CX, 8.46)]))
add(line_shape(i, [(CX, 8.02), (CX, 7.60)]))
add(line_shape(i, [(5.40, 7.15), (5.55, 7.15)]))
add(label(i, 5.47, 7.40, "是"))
add(line_shape(i, [(CX, 6.70), (CX, 6.20)]))
add(label(i, 4.40, 6.45, "否"))
add(line_shape(i, [(6.55, 6.93), (6.55, 5.18), (5.55, 5.18)]))
add(line_shape(i, [(CX, 5.76), (CX, 5.40)]))
add(line_shape(i, [(CX, 4.96), (CX, 4.70)]))
add(line_shape(i, [(CX, 4.26), (CX, 3.87)]))
add(line_shape(i, [(3.20, 3.42), (1.10, 3.42), (1.10, 7.15), (3.10, 7.15)]))
add(label(i, 1.28, 3.64, "是"))
add(line_shape(i, [(CX, 2.97), (CX, 2.64)]))
add(label(i, 4.40, 2.82, "否"))
add(line_shape(i, [(CX, 2.20), (CX, 1.96)]))
add(line_shape(i, [(CX, 1.52), (CX, 1.29)]))
add(note(i, CX, 0.42, "说明：n 为数值位数，本实验 n = 4，共累加并右移 4 次"))
make(os.path.join(OUT, "实验2-原码一位乘法流程图.vsdx"), S)

# ---------- 图2：原码恢复余数除法 ----------
S, i = [], 1
add(oval(i, CX, 10.45, 1.1, 0.42, "开始"))
add(rect(i, CX, 9.68, 3.4, 0.44, "输入 X、Y（各 1 位符号位 + 4 位数值位）"))
add(rect(i, CX, 8.92, 3.8, 0.44, "Qs ← Xs ⊕ Ys，Rs ← Xs；取绝对值 |X|、|Y|"))
add(rect(i, CX, 8.24, 3.4, 0.44, "R ← |X|（双符号位），i ← 0"))
add(rect(i, CX, 7.52, 3.4, 0.44, "R ← R - |Y|（加 [-|Y|]补）"))
add(diamond(i, CX, 6.45, 2.3, 0.9, "R ≥ 0？"))
add(rect(i, 6.70, 6.45, 1.5, 0.44, "上商 1"))
add(rect(i, CX, 5.32, 3.5, 0.44, "上商 0，R ← R + |Y|（恢复余数）"))
add(rect(i, CX, 4.52, 3.0, 0.44, "R 左移 1 位，i ← i + 1"))
add(diamond(i, CX, 3.48, 2.3, 0.9, "i = n+1？"))
add(rect(i, CX, 2.44, 3.9, 0.44, "拼接符号：Q ← Qs.商，R ← Rs.余数"))
add(rect(i, CX, 1.76, 2.4, 0.44, "输出商 Q、余数 R"))
add(oval(i, CX, 1.08, 1.1, 0.42, "结束"))
add(line_shape(i, [(CX, 10.24), (CX, 9.90)]))
add(line_shape(i, [(CX, 9.46), (CX, 9.14)]))
add(line_shape(i, [(CX, 8.70), (CX, 8.46)]))
add(line_shape(i, [(CX, 8.02), (CX, 7.74)]))
add(line_shape(i, [(CX, 7.30), (CX, 6.90)]))
add(line_shape(i, [(5.40, 6.45), (5.95, 6.45)]))
add(label(i, 5.66, 6.70, "是"))
add(line_shape(i, [(CX, 6.00), (CX, 5.54)]))
add(label(i, 4.40, 5.77, "否"))
add(line_shape(i, [(6.70, 6.23), (6.70, 4.52), (5.75, 4.52)]))
add(line_shape(i, [(CX, 5.10), (CX, 4.74)]))
add(line_shape(i, [(CX, 4.30), (CX, 3.93)]))
add(line_shape(i, [(3.10, 3.48), (1.10, 3.48), (1.10, 7.52), (2.55, 7.52)]))
add(label(i, 1.28, 3.70, "是"))
add(line_shape(i, [(CX, 3.03), (CX, 2.66)]))
add(label(i, 4.40, 2.86, "否"))
add(line_shape(i, [(CX, 2.22), (CX, 1.98)]))
add(line_shape(i, [(CX, 1.54), (CX, 1.29)]))
add(note(i, CX, 0.42, "说明：共做 n+1 次；最后一次不左移，若末位商 0 需恢复余数；小数余数再右移 n 位"))
make(os.path.join(OUT, "实验2-原码恢复余数除法流程图.vsdx"), S)
