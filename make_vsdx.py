# -*- coding: utf-8 -*-
"""直接构建 Visio .vsdx（OpenXML 包）格式的两张算法流程图，形状完全可编辑。"""
import os, html, zipfile, shutil

WS = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(WS, "实验2-流程图")
os.makedirs(OUT, exist_ok=True)

BLUE  = dict(fill="#E6F1FB", line="#185FA5", text="#0C447C")
AMBER = dict(fill="#FAEEDA", line="#854F0B", text="#633806")
GRAY  = dict(fill="#F1EFE8", line="#5F5E5A",  text="#2C2C2A")
EDGE, LBL = "#888780", "#5F5E5A"
CX = 4.25
PT10 = 0.1388888888888889   # 10pt
PT9  = 0.125                # 9pt

def esc(s): return html.escape(s, quote=False)

def cell(n, v):
    return '<Cell N="%s" V="%s"/>' % (n, v)

def geo_section(rows):
    body = (cell("NoFill", "0") + cell("NoLine", "0") + cell("NoShow", "0")
            + cell("NoSnap", "0") + cell("NoQuickDrag", "0"))
    for k, (t, pts) in enumerate(rows, start=1):
        r = '<Row T="%s" IX="%d">' % (t, k)
        for n, v in pts:
            r += cell(n, v)
        r += '</Row>'
        body += r
    return '<Section N="Geometry" IX="0">%s</Section>' % body

def shape(sid, cx, cy, w, h, text, style, rows, extra="", char=PT10, fpat="1"):
    cells = (
        cell("PinX", f"{cx:.4f}") + cell("PinY", f"{cy:.4f}")
        + cell("Width", f"{w:.4f}") + cell("Height", f"{h:.4f}")
        + cell("LocPinX", f"{w/2:.4f}") + cell("LocPinY", f"{h/2:.4f}")
        + cell("Angle", "0")
        + cell("FillForegnd", style["fill"]) + cell("FillBkgnd", "#FFFFFF")
        + cell("FillPattern", fpat)
        + cell("LineColor", style["line"]) + cell("LineWeight", "0.01")
        + cell("VerticalAlign", "1")
    )
    charsec = ('<Section N="Character"><Row IX="0"><Cell N="Size" V="%s"/>'
               '<Cell N="Color" V="%s"/></Row></Section>' % (char, style["text"]))
    parasec = '<Section N="Paragraph"><Row IX="0"><Cell N="HorzAlign" V="1"/></Row></Section>'
    txt = "<Text>%s</Text>" % esc(text) if text else ""
    return ('<Shape ID="%d" Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0">%s%s'
            '%s%s%s</Shape>' % (sid, cells, extra, charsec, parasec,
                                geo_section(rows)) + txt)

def rect(sid, cx, cy, w, h, text, style=BLUE, char=PT10):
    rows = [("MoveTo", [("X", 0), ("Y", 0)]), ("LineTo", [("X", w), ("Y", 0)]),
            ("LineTo", [("X", w), ("Y", h)]), ("LineTo", [("X", 0), ("Y", h)]),
            ("LineTo", [("X", 0), ("Y", 0)])]
    return shape(sid, cx, cy, w, h, text, style, rows,
                 extra=cell("Rounding", "0.06"), char=char)

def diamond(sid, cx, cy, w, h, text):
    rows = [("MoveTo", [("X", w/2), ("Y", h)]), ("LineTo", [("X", w), ("Y", h/2)]),
            ("LineTo", [("X", w/2), ("Y", 0)]), ("LineTo", [("X", 0), ("Y", h/2)]),
            ("LineTo", [("X", w/2), ("Y", h)])]
    return shape(sid, cx, cy, w, h, text, AMBER, rows)

def ellipse(sid, cx, cy, w, h, text):
    rows = [("Ellipse", [("X", 0), ("Y", h/2), ("A", w), ("B", h/2),
                         ("C", w/2), ("D", h)])]
    return shape(sid, cx, cy, w, h, text, GRAY, rows)

def line_shape(sid, pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = max(x1 - x0, 0.0001), max(y1 - y0, 0.0001)
    rows = []
    for k, (px, py) in enumerate(pts):
        t = "MoveTo" if k == 0 else "LineTo"
        rows.append((t, [("X", round(px - x0, 4)), ("Y", round(py - y0, 4))]))
    extra = cell("EndArrow", "4") + cell("EndArrowSize", "2")
    return shape(sid, (x0 + x1) / 2, (y0 + y1) / 2, w, h, "", GRAY, rows,
                 extra=extra, char=PT9)

def label(sid, x, y, text):
    rows = [("MoveTo", [("X", 0), ("Y", 0)]), ("LineTo", [("X", 0.4), ("Y", 0.18)])]
    return shape(sid, x, y, 0.4, 0.18, text, dict(fill="#FFFFFF", line=LBL, text=LBL),
                 rows, extra=cell("LinePattern", "0") + cell("FillPattern", "0"),
                 char=PT9)

def note(sid, x, y, text):
    rows = [("MoveTo", [("X", 0), ("Y", 0)]), ("LineTo", [("X", 5.0), ("Y", 0.2)])]
    return shape(sid, x, y, 5.0, 0.2, text, dict(fill="#FFFFFF", line=LBL, text=LBL),
                 rows, extra=cell("LinePattern", "0") + cell("FillPattern", "0"),
                 char=PT9)

def fmt(v):
    return ("%g" % round(v, 4)) if isinstance(v, (int, float)) else v

def make_vsdx(path, shapes_xml):
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/visio/document.xml" ContentType="application/vnd.ms-visio.drawing.main+xml"/>'
          '<Override PartName="/visio/pages/pages.xml" ContentType="application/vnd.ms-visio.pages+xml"/>'
          '<Override PartName="/visio/pages/page1.xml" ContentType="application/vnd.ms-visio.page+xml"/>'
          '</Types>')
    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/document" Target="visio/document.xml"/>'
                 '<Relationship Id="rId2" Type="http://schemas.microsoft.com/visio/2010/relationships/pages" Target="visio/pages/pages.xml"/>'
                 '</Relationships>')
    doc = ('<?xml version="1.0" encoding="utf-8"?>'
           '<VisioDocument xmlns="http://schemas.microsoft.com/office/visio/2012/main" '
           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xml:space="preserve">'
           '<DocumentSettings TopPage="0" DefaultTextStyle="0" DefaultLineStyle="0" '
           'DefaultFillStyle="0" DefaultGuideStyle="0"/>'
           '<StyleSheets>'
           '<StyleSheet ID="0" NameU="No Style" Name="No Style">'
           '<Cell N="EnableLineProps" V="1"/><Cell N="EnableFillProps" V="1"/><Cell N="EnableTextProps" V="1"/>'
           '<Cell N="LineWeight" V="0.01"/><Cell N="LineColor" V="#000000"/><Cell N="LinePattern" V="1"/>'
           '<Cell N="BeginArrow" V="0"/><Cell N="EndArrow" V="0"/>'
           '<Cell N="FillForegnd" V="#FFFFFF"/><Cell N="FillBkgnd" V="#FFFFFF"/><Cell N="FillPattern" V="1"/>'
           '<Cell N="VerticalAlign" V="1"/>'
           '</StyleSheet>'
           '</StyleSheets>'
           '</VisioDocument>')
    doc_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/pages" Target="pages/pages.xml"/>'
                '</Relationships>')
    pages = ('<?xml version="1.0" encoding="utf-8"?>'
             '<Pages xmlns="http://schemas.microsoft.com/office/visio/2012/main" '
             'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xml:space="preserve">'
             '<Page ID="0" NameU="Page-1" Name="页-1" ViewScale="-1" ViewCenterX="4.25" ViewCenterY="5.5">'
             '<PageSheet LineStyle="0" FillStyle="0" TextStyle="0">'
             + cell("PageWidth", "8.5") + cell("PageHeight", "11")
             + cell("ShdwOffsetX", "0.125") + cell("ShdwOffsetY", "-0.125")
             + cell("PageScale", "1") + cell("DrawingScale", "1")
             + cell("DrawingSizeType", "3") + cell("DrawingScaleType", "0")
             + cell("PrintPageOrientation", "1")
             + '</PageSheet><Rel r:id="rId1"/></Page></Pages>')
    page_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/page" Target="page1.xml"/>'
                 '</Relationships>')
    page1 = ('<?xml version="1.0" encoding="utf-8"?>'
             '<PageContents xmlns="http://schemas.microsoft.com/office/visio/2012/main" '
             'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xml:space="preserve">'
             '<Shapes>' + "".join(shapes_xml) + '</Shapes></PageContents>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("visio/document.xml", doc)
        z.writestr("visio/_rels/document.xml.rels", doc_rels)
        z.writestr("visio/pages/pages.xml", pages)
        z.writestr("visio/pages/_rels/pages.xml.rels", page_rels)
        z.writestr("visio/pages/page1.xml", page1)
    print("written:", path)

# ---------------- 图1：原码一位乘法 ----------------
S, i = [], 1
def add(s):
    global i
    S.append(s); i += 1

add(ellipse(i, CX, 10.45, 1.1, 0.42, "开始"))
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
add(ellipse(i, CX, 1.08, 1.1, 0.42, "结束"))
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
make_vsdx(os.path.join(OUT, "实验2-原码一位乘法流程图.vsdx"), S)

# ---------------- 图2：原码恢复余数除法 ----------------
S, i = [], 1
add(ellipse(i, CX, 10.45, 1.1, 0.42, "开始"))
add(rect(i, CX, 9.68, 3.4, 0.44, "输入 X、Y（各 1 位符号位 + 4 位数值位）"))
add(rect(i, CX, 8.92, 3.8, 0.44, "Qs ← Xs ⊕ Ys，Rs ← Xs；取绝对值 |X|、|Y|"))
add(rect(i, CX, 8.24, 3.4, 0.44, "R ← |X|（双符号位），i ← 0"))
add(rect(i, CX, 7.52, 3.4, 0.44, "R ← R − |Y|（加 [−|Y|]补）"))
add(diamond(i, CX, 6.45, 2.3, 0.9, "R ≥ 0？"))
add(rect(i, 6.70, 6.45, 1.5, 0.44, "上商 1"))
add(rect(i, CX, 5.32, 3.5, 0.44, "上商 0，R ← R + |Y|（恢复余数）"))
add(rect(i, CX, 4.52, 3.0, 0.44, "R 左移 1 位，i ← i + 1"))
add(diamond(i, CX, 3.48, 2.3, 0.9, "i = n+1？"))
add(rect(i, CX, 2.44, 3.9, 0.44, "拼接符号：Q ← Qs.商，R ← Rs.余数"))
add(rect(i, CX, 1.76, 2.4, 0.44, "输出商 Q、余数 R"))
add(ellipse(i, CX, 1.08, 1.1, 0.42, "结束"))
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
make_vsdx(os.path.join(OUT, "实验2-原码恢复余数除法流程图.vsdx"), S)
