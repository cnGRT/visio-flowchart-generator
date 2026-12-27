# -*- coding: utf-8 -*-
"""生成 VBA 宏文件（GBK 编码，供 Visio VBE 导入），运行后由 Visio 原生绘制两张流程图并保存为 vsdx。"""
import os

WS = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(WS, "实验2-流程图")
BAS = os.path.join(WS, "make_flowchart_macro.bas")

def vba_str(s):
    s = s.replace("\u2212", "-")
    parts, cur, expr = [], "", []
    for ch in s:
        try:
            ch.encode("gbk")
            cur += ch
        except UnicodeEncodeError:
            expr.append('"%s"' % cur if cur else "")
            expr.append("ChrW(&H%04X)" % ord(ch))
            cur = ""
    expr.append('"%s"' % cur if cur else "")
    expr = [e for e in expr if e]
    return " & ".join(expr) if expr else '""'

MULT_SHAPES = [
    ("oval",  4.25, 10.45, 1.1, 0.42, "开始"),
    ("rect",  4.25,  9.68, 3.4, 0.44, "输入 X、Y（各 1 位符号位 + 4 位数值位）"),
    ("rect",  4.25,  8.92, 3.6, 0.44, "符号：Ps ← Xs ⊕ Ys；数值：取 |X|、|Y|"),
    ("rect",  4.25,  8.24, 3.2, 0.44, "P ← 0，i ← 1（从乘数最低位开始）"),
    ("diam",  4.25,  7.15, 2.3, 0.90, "Yi = 1？"),
    ("rect",  6.55,  7.15, 2.0, 0.44, "P ← P + |X|"),
    ("rect",  4.25,  5.98, 1.9, 0.44, "P ← P + 0"),
    ("rect",  4.25,  5.18, 2.6, 0.44, "P 逻辑右移 1 位"),
    ("rect",  4.25,  4.48, 1.9, 0.44, "i ← i + 1"),
    ("diam",  4.25,  3.42, 2.1, 0.90, "i ≤ n？"),
    ("rect",  4.25,  2.42, 3.2, 0.44, "积 ← Ps . P（拼接符号位）"),
    ("rect",  4.25,  1.74, 2.2, 0.44, "输出 X · Y"),
    ("oval",  4.25,  1.08, 1.1, 0.42, "结束"),
]
MULT_EDGES = [
    [(4.25,10.24),(4.25,9.90)], [(4.25,9.46),(4.25,9.14)],
    [(4.25,8.70),(4.25,8.46)], [(4.25,8.02),(4.25,7.60)],
    [(5.40,7.15),(5.55,7.15)], [(4.25,6.70),(4.25,6.20)],
    [(6.55,6.93),(6.55,5.18),(5.55,5.18)], [(4.25,5.76),(4.25,5.40)],
    [(4.25,4.96),(4.25,4.70)], [(4.25,4.26),(4.25,3.87)],
    [(3.20,3.42),(1.10,3.42),(1.10,7.15),(3.10,7.15)],
    [(4.25,2.97),(4.25,2.64)], [(4.25,2.20),(4.25,1.96)],
    [(4.25,1.52),(4.25,1.29)],
]
MULT_LABELS = [(5.47,7.40,"是"), (4.40,6.45,"否"), (1.28,3.64,"是"), (4.40,2.82,"否")]
MULT_NOTE = (4.25, 0.42, "说明：n 为数值位数，本实验 n = 4，共累加并右移 4 次")

DIV_SHAPES = [
    ("oval",  4.25, 10.45, 1.1, 0.42, "开始"),
    ("rect",  4.25,  9.68, 3.4, 0.44, "输入 X、Y（各 1 位符号位 + 4 位数值位）"),
    ("rect",  4.25,  8.92, 3.8, 0.44, "Qs ← Xs ⊕ Ys，Rs ← Xs；取绝对值 |X|、|Y|"),
    ("rect",  4.25,  8.24, 3.4, 0.44, "R ← |X|（双符号位），i ← 0"),
    ("rect",  4.25,  7.52, 3.4, 0.44, "R ← R - |Y|（加 [-|Y|]补）"),
    ("diam",  4.25,  6.45, 2.3, 0.90, "R ≥ 0？"),
    ("rect",  6.70,  6.45, 1.5, 0.44, "上商 1"),
    ("rect",  4.25,  5.32, 3.5, 0.44, "上商 0，R ← R + |Y|（恢复余数）"),
    ("rect",  4.25,  4.52, 3.0, 0.44, "R 左移 1 位，i ← i + 1"),
    ("diam",  4.25,  3.48, 2.3, 0.90, "i = n+1？"),
    ("rect",  4.25,  2.44, 3.9, 0.44, "拼接符号：Q ← Qs.商，R ← Rs.余数"),
    ("rect",  4.25,  1.76, 2.4, 0.44, "输出商 Q、余数 R"),
    ("oval",  4.25,  1.08, 1.1, 0.42, "结束"),
]
DIV_EDGES = [
    [(4.25,10.24),(4.25,9.90)], [(4.25,9.46),(4.25,9.14)],
    [(4.25,8.70),(4.25,8.46)], [(4.25,8.02),(4.25,7.74)],
    [(4.25,7.30),(4.25,6.90)], [(5.40,6.45),(5.95,6.45)],
    [(4.25,6.00),(4.25,5.54)], [(6.70,6.23),(6.70,4.52),(5.75,4.52)],
    [(4.25,5.10),(4.25,4.74)], [(4.25,4.30),(4.25,3.93)],
    [(3.10,3.48),(1.10,3.48),(1.10,7.52),(2.55,7.52)],
    [(4.25,3.03),(4.25,2.66)], [(4.25,2.22),(4.25,1.98)],
    [(4.25,1.54),(4.25,1.29)],
]
DIV_LABELS = [(5.66,6.70,"是"), (4.40,5.77,"否"), (1.28,3.70,"是"), (4.40,2.86,"否")]
DIV_NOTE = (4.25, 0.42, "说明：共做 n+1 次；最后一次不左移，若末位商 0 需恢复余数；小数余数再右移 n 位")

HELPERS = r'''
Public Function OutDir() As String
    OutDir = Environ$("USERPROFILE") & "\visio-flowcharts\"
    If Dir(OutDir, vbDirectory) = "" Then MkDir OutDir
End Function

Sub StyleShape(s As Shape, fillc As String, linec As String, txtc As String)
    s.Cells("FillForegnd").FormulaU = fillc
    s.Cells("FillBkgnd").FormulaU = "RGB(255,255,255)"
    s.Cells("FillPattern").FormulaU = "1"
    s.Cells("LineColor").FormulaU = linec
    s.Cells("LineWeight").FormulaU = "0.01 in"
    s.Cells("Char.Size").FormulaU = "10 pt"
    s.Cells("Char.Color").FormulaU = txtc
    s.Cells("VerticalAlign").FormulaU = "1"
End Sub

Sub StyleSeg(s As Shape, arrow As Boolean)
    s.Cells("FillPattern").FormulaU = "0"
    s.Cells("LineColor").FormulaU = "RGB(136,135,128)"
    s.Cells("LineWeight").FormulaU = "0.01 in"
    If arrow Then
        s.Cells("EndArrow").FormulaU = "4"
        s.Cells("EndArrowSize").FormulaU = "2"
    End If
End Sub

Sub StyleLabel(s As Shape)
    s.Cells("LinePattern").FormulaU = "0"
    s.Cells("FillPattern").FormulaU = "0"
    s.Cells("Char.Size").FormulaU = "9 pt"
    s.Cells("Char.Color").FormulaU = "RGB(95,94,90)"
    s.Cells("VerticalAlign").FormulaU = "1"
End Sub

Sub RRect(pg As Page, cx As Double, cy As Double, w As Double, h As Double, txt As String)
    Dim s As Shape
    Set s = pg.DrawRectangle(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    s.Cells("Rounding").FormulaU = "0.06 in"
    StyleShape s, "RGB(230,241,251)", "RGB(24,95,165)", "RGB(12,68,124)"
    s.Text = txt
End Sub

Sub Diam(pg As Page, cx As Double, cy As Double, w As Double, h As Double, txt As String)
    Dim a(9) As Double
    a(0) = cx: a(1) = cy + h / 2
    a(2) = cx + w / 2: a(3) = cy
    a(4) = cx: a(5) = cy - h / 2
    a(6) = cx - w / 2: a(7) = cy
    a(8) = cx: a(9) = cy + h / 2
    Dim s As Shape
    Set s = pg.DrawPolyline(a, 0)
    StyleShape s, "RGB(250,238,218)", "RGB(133,79,11)", "RGB(99,56,6)"
    s.Text = txt
End Sub

Sub Oval(pg As Page, cx As Double, cy As Double, w As Double, h As Double, txt As String)
    Dim s As Shape
    Set s = pg.DrawOval(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    StyleShape s, "RGB(241,239,232)", "RGB(95,94,90)", "RGB(44,44,42)"
    s.Text = txt
End Sub

Sub Edge(pg As Page, pts As Variant)
    Dim k As Integer
    Dim s As Shape
    For k = 0 To UBound(pts) - 1
        Set s = pg.DrawLine(pts(k)(0), pts(k)(1), pts(k + 1)(0), pts(k + 1)(1))
        StyleSeg s, (k = UBound(pts) - 1)
    Next k
End Sub

Sub Lbl(pg As Page, cx As Double, cy As Double, txt As String)
    Dim s As Shape
    Set s = pg.DrawRectangle(cx - 0.3, cy - 0.1, cx + 0.3, cy + 0.1)
    StyleLabel s
    s.Text = txt
End Sub

Sub Note(pg As Page, cx As Double, cy As Double, txt As String)
    Dim s As Shape
    Set s = pg.DrawRectangle(cx - 2.5, cy - 0.12, cx + 2.5, cy + 0.12)
    StyleLabel s
    s.Text = txt
End Sub

Function NewPage(doc As Document) As Page
    Dim pg As Page
    Set pg = doc.Pages(1)
    pg.PageSheet.Cells("PageWidth").FormulaU = "8.5 in"
    pg.PageSheet.Cells("PageHeight").FormulaU = "11 in"
    Set NewPage = pg
End Function
'''

def emit_body(pg_var, shapes, edges, labels, note):
    lines = []
    arr = 0
    for kind, cx, cy, w, h, txt in shapes:
        t = vba_str(txt)
        if kind == "rect":
            lines.append("    RRect %s, %s, %s, %s, %s, %s" % (pg_var, cx, cy, w, h, t))
        elif kind == "diam":
            lines.append("    Diam %s, %s, %s, %s, %s, %s" % (pg_var, cx, cy, w, h, t))
        else:
            lines.append("    Oval %s, %s, %s, %s, %s, %s" % (pg_var, cx, cy, w, h, t))
    arr = 0
    for pts in edges:
        arr += 1
        decl = "    Dim e%d(%d) As Double" % (arr, len(pts) * 2 - 1)
        vals = []
        for i, p in enumerate(pts):
            vals.append("e%d(%d) = %s: e%d(%d) = %s" % (arr, i*2, p[0], arr, i*2+1, p[1]))
        lines.append(decl)
        lines.append("    " + " ".join(vals))
        lines.append("    Edge %s, e%d" % (pg_var, arr))
    for cx, cy, txt in labels:
        lines.append("    Lbl %s, %s, %s, %s" % (pg_var, cx, cy, vba_str(txt)))
    nx, ny, ntxt = note
    lines.append("    Note %s, %s, %s, %s" % (pg_var, nx, ny, vba_str(ntxt)))
    return "\n".join(lines)

code = ["Attribute VB_Name = \"M1\"", "Option Explicit", HELPERS, ""]

code.append("Sub MakeMultOn(doc As Document)")
code.append("    Dim pg As Page")
code.append("    Set pg = NewPage(doc)")
code.append(emit_body("pg", MULT_SHAPES, MULT_EDGES, MULT_LABELS, MULT_NOTE))
code.append("End Sub")
code.append("")
code.append("Sub MakeDivOn(doc As Document)")
code.append("    Dim pg As Page")
code.append("    Set pg = NewPage(doc)")
code.append(emit_body("pg", DIV_SHAPES, DIV_EDGES, DIV_LABELS, DIV_NOTE))
code.append("End Sub")
code.append("")
code.append("Sub MakeAll()")
code.append("    Dim doc As Document")
code.append('    Set doc = Application.Documents.Add("")')
code.append("    MakeMultOn doc")
code.append('    doc.SaveAs OutDir() & "实验2-原码一位乘法流程图.vsdx"')
code.append("    doc.Close")
code.append("    Dim doc2 As Document")
code.append('    Set doc2 = Application.Documents.Add("")')
code.append("    MakeDivOn doc2")
code.append('    doc2.SaveAs OutDir() & "实验2-原码恢复余数除法流程图.vsdx"')
code.append("    doc2.Close")
code.append('    Application.Documents.Open OutDir() & "实验2-原码一位乘法流程图.vsdx"')
code.append("End Sub")

src = "\n".join(code)
src.encode("gbk")
with open(BAS, "w", encoding="gbk") as f:
    f.write(src)
print("written:", BAS, len(src), "chars")
