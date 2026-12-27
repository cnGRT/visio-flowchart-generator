# -*- coding: utf-8 -*-
"""生成实验2两张算法流程图的 Visio VDX 文件（形状完全可编辑）。"""
import os, html

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "实验2-流程图")
os.makedirs(OUT, exist_ok=True)

BLUE   = dict(fill="RGB(230,241,251)", line="RGB(24,95,165)",  text="RGB(12,68,124)")
AMBER  = dict(fill="RGB(250,238,218)", line="RGB(133,79,11)",  text="RGB(99,56,6)")
GRAY   = dict(fill="RGB(241,239,232)", line="RGB(95,94,90)",   text="RGB(44,44,42)")
EDGE   = "RGB(136,135,128)"
LBL    = "RGB(95,94,90)"
CX = 4.25

def esc(s): return html.escape(s, quote=False)

def shape(sid, x, y, w, h, text, style, geom, extra_cells="", char_size='0.13888888888888889'):
    para = '<Section N="Paragraph"><Row IX="0"><Cell N="HorzAlign" V="1"/></Row></Section>'
    char = ('<Section N="Character"><Row IX="0"><Cell N="Size" V="%s" U="PT"/>'
            '<Cell N="Color" V="%s"/></Row></Section>') % (char_size, style["text"])
    txt = "<Text>%s</Text>" % esc(text) if text else ""
    return (
        '<Shape ID="{sid}" Type="Shape" Master="-1">'
        '<Cell N="PinX" V="{x}"/><Cell N="PinY" V="{y}"/>'
        '<Cell N="Width" V="{w}"/><Cell N="Height" V="{h}"/>'
        '<Cell N="LocPinX" V="{lpx}"/><Cell N="LocPinY" V="{lpy}"/>'
        '<Cell N="Angle" V="0"/>'
        '<Cell N="FillForegnd" V="{fill}"/><Cell N="FillPattern" V="1"/>'
        '<Cell N="LineColor" V="{line}"/><Cell N="LineWeight" V="0.01"/>'
        '<Cell N="VerticalAlign" V="1"/>'
        "{extra}"
        "{char}{para}"
        '<Section N="Geometry" IX="0">{geom}</Section>'
        "{txt}</Shape>"
    ).format(sid=sid, x=x, y=y, w=w, h=h, lpx=w/2, lpy=h/2,
             fill=style["fill"], line=style["line"],
             extra=extra_cells, char=char, para=para, geom=geom, txt=txt)

def rect(sid, cx, cy, w, h, text, style=BLUE):
    g = ('<Row T="RelMoveTo" IX="1"><Cell N="X" V="0"/><Cell N="Y" V="0"/></Row>'
         '<Row T="RelLineTo" IX="2"><Cell N="X" V="1"/><Cell N="Y" V="0"/></Row>'
         '<Row T="RelLineTo" IX="3"><Cell N="X" V="1"/><Cell N="Y" V="1"/></Row>'
         '<Row T="RelLineTo" IX="4"><Cell N="X" V="0"/><Cell N="Y" V="1"/></Row>'
         '<Row T="RelLineTo" IX="5"><Cell N="X" V="0"/><Cell N="Y" V="0"/></Row>')
    return shape(sid, cx, cy, w, h, text, style, g, '<Cell N="Rounding" V="0.06"/>')

def diamond(sid, cx, cy, w, h, text):
    g = ('<Row T="RelMoveTo" IX="1"><Cell N="X" V="0.5"/><Cell N="Y" V="1"/></Row>'
         '<Row T="RelLineTo" IX="2"><Cell N="X" V="1"/><Cell N="Y" V="0.5"/></Row>'
         '<Row T="RelLineTo" IX="3"><Cell N="X" V="0.5"/><Cell N="Y" V="0"/></Row>'
         '<Row T="RelLineTo" IX="4"><Cell N="X" V="0"/><Cell N="Y" V="0.5"/></Row>'
         '<Row T="RelLineTo" IX="5"><Cell N="X" V="0.5"/><Cell N="Y" V="1"/></Row>')
    return shape(sid, cx, cy, w, h, text, AMBER, g)

def ellipse(sid, cx, cy, w, h, text):
    g = ('<Row T="RelEllipse" IX="1"><Cell N="X" V="0"/><Cell N="Y" V="0.5"/>'
         '<Cell N="A" V="1"/><Cell N="B" V="0.5"/>'
         '<Cell N="C" V="0.5"/><Cell N="D" V="1"/></Row>')
    return shape(sid, cx, cy, w, h, text, GRAY, g)

def line_shape(sid, pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, x1 = min(xs), max(xs); y0, y1 = min(ys), max(ys)
    w, h = max(x1 - x0, 0.0), max(y1 - y0, 0.0)
    rows = []
    for i, (px, py) in enumerate(pts):
        t = "MoveTo" if i == 0 else "LineTo"
        rows.append('<Row T="%s" IX="%d"><Cell N="X" V="%g"/><Cell N="Y" V="%g"/></Row>'
                    % (t, i + 1, px - x0, py - y0))
    extra = ('<Cell N="LineColor" V="%s"/><Cell N="EndArrow" V="4"/>'
             '<Cell N="EndArrowSize" V="2"/>' % EDGE)
    return shape(sid, (x0 + x1) / 2, (y0 + y1) / 2, w, h, "", GRAY,
                 "".join(rows), extra_cells=extra)

def label(sid, x, y, text, size='0.125'):
    g = ('<Row T="RelMoveTo" IX="1"><Cell N="X" V="0"/><Cell N="Y" V="0"/></Row>'
         '<Row T="RelLineTo" IX="2"><Cell N="X" V="1"/><Cell N="Y" V="0"/></Row>'
         '<Row T="RelLineTo" IX="3"><Cell N="X" V="1"/><Cell N="Y" V="1"/></Row>'
         '<Row T="RelLineTo" IX="4"><Cell N="X" V="0"/><Cell N="Y" V="1"/></Row>')
    style = dict(fill="RGB(255,255,255)", line=LBL, text=LBL)
    return shape(sid, x, y, 0.4, 0.18, text, style, g,
                 extra_cells='<Cell N="LinePattern" V="0"/><Cell N="FillPattern" V="0"/>',
                 char_size=size)

def note_text(sid, x, y, text):
    g = ('<Row T="RelMoveTo" IX="1"><Cell N="X" V="0"/><Cell N="Y" V="0"/></Row>'
         '<Row T="RelLineTo" IX="2"><Cell N="X" V="1"/><Cell N="Y" V="0"/></Row>')
    style = dict(fill="RGB(255,255,255)", line=LBL, text=LBL)
    return shape(sid, x, y, 5.0, 0.2, text, style, g,
                 extra_cells='<Cell N="LinePattern" V="0"/><Cell N="FillPattern" V="0"/>')

def vdoc(shapes):
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<VisioDocument xmlns="http://schemas.microsoft.com/visio/2003/core" '
        'xmlns:v="http://schemas.microsoft.com/visio/2003/core" xml:space="preserve">\n'
        '<DocumentSettings TopPage="0" DefaultTextStyle="0" DefaultLineStyle="0" '
        'DefaultFillStyle="0" DefaultGuideStyle="0"/>\n'
        '<Pages><Page ID="0" Background="0" BackPage="-1" '
        'ViewScale="-1" ViewCenterX="4.25" ViewCenterY="5.5">\n'
        '<PageSheet>'
        '<Cell N="PageWidth" V="8.5"/><Cell N="PageHeight" V="11"/>'
        '<Cell N="ShdwOffsetX" V="0.125"/><Cell N="ShdwOffsetY" V="-0.125"/>'
        '<Cell N="PageScale" V="1" U="IN_F"/><Cell N="DrawingScale" V="1" U="IN_F"/>'
        '<Cell N="DrawingSizeType" V="0"/><Cell N="DrawingScaleType" V="0"/>'
        '<Cell N="InhibitSnap" V="0"/><Cell N="PageLockReplace" V="0"/>'
        '<Cell N="PageLockDuplicate" V="0"/><Cell N="UIVisibility" V="0"/>'
        '<Cell N="ShdwType" V="0"/><Cell N="ShdwScaleFactor" V="1"/>'
        '<Cell N="DrawingResizeType" V="0"/>'
        '</PageSheet>\n<Shapes>\n' + "\n".join(shapes) + '\n</Shapes>\n'
        '</Page>\n</Pages>\n</VisioDocument>\n'
    )

def save(name, shapes):
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(vdoc(shapes))
    print("written:", p)

# ---------- 图1：原码一位乘法 ----------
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
add(note_text(i, CX, 0.42, "说明：n 为数值位数，本实验 n = 4，共累加并右移 4 次"))
save("实验2-原码一位乘法流程图.vdx", S)

# ---------- 图2：原码恢复余数除法 ----------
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
add(note_text(i, CX, 0.42, "说明：共做 n+1 次；最后一次不左移，若末位商 0 需恢复余数；小数余数再右移 n 位"))
save("实验2-原码恢复余数除法流程图.vdx", S)
