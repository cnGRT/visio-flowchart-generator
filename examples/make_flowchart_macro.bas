Attribute VB_Name = "M1"
Option Explicit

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


Sub MakeMultOn(doc As Document)
    Dim pg As Page
    Set pg = NewPage(doc)
    Oval pg, 4.25, 10.45, 1.1, 0.42, "开始"
    RRect pg, 4.25, 9.68, 3.4, 0.44, "输入 X、Y（各 1 位符号位 + 4 位数值位）"
    RRect pg, 4.25, 8.92, 3.6, 0.44, "符号：Ps ← Xs ⊕ Ys；数值：取 |X|、|Y|"
    RRect pg, 4.25, 8.24, 3.2, 0.44, "P ← 0，i ← 1（从乘数最低位开始）"
    Diam pg, 4.25, 7.15, 2.3, 0.9, "Yi = 1？"
    RRect pg, 6.55, 7.15, 2.0, 0.44, "P ← P + |X|"
    RRect pg, 4.25, 5.98, 1.9, 0.44, "P ← P + 0"
    RRect pg, 4.25, 5.18, 2.6, 0.44, "P 逻辑右移 1 位"
    RRect pg, 4.25, 4.48, 1.9, 0.44, "i ← i + 1"
    Diam pg, 4.25, 3.42, 2.1, 0.9, "i ≤ n？"
    RRect pg, 4.25, 2.42, 3.2, 0.44, "积 ← Ps . P（拼接符号位）"
    RRect pg, 4.25, 1.74, 2.2, 0.44, "输出 X · Y"
    Oval pg, 4.25, 1.08, 1.1, 0.42, "结束"
    Dim e1(3) As Double
    e1(0) = 4.25: e1(1) = 10.24 e1(2) = 4.25: e1(3) = 9.9
    Edge pg, e1
    Dim e2(3) As Double
    e2(0) = 4.25: e2(1) = 9.46 e2(2) = 4.25: e2(3) = 9.14
    Edge pg, e2
    Dim e3(3) As Double
    e3(0) = 4.25: e3(1) = 8.7 e3(2) = 4.25: e3(3) = 8.46
    Edge pg, e3
    Dim e4(3) As Double
    e4(0) = 4.25: e4(1) = 8.02 e4(2) = 4.25: e4(3) = 7.6
    Edge pg, e4
    Dim e5(3) As Double
    e5(0) = 5.4: e5(1) = 7.15 e5(2) = 5.55: e5(3) = 7.15
    Edge pg, e5
    Dim e6(3) As Double
    e6(0) = 4.25: e6(1) = 6.7 e6(2) = 4.25: e6(3) = 6.2
    Edge pg, e6
    Dim e7(5) As Double
    e7(0) = 6.55: e7(1) = 6.93 e7(2) = 6.55: e7(3) = 5.18 e7(4) = 5.55: e7(5) = 5.18
    Edge pg, e7
    Dim e8(3) As Double
    e8(0) = 4.25: e8(1) = 5.76 e8(2) = 4.25: e8(3) = 5.4
    Edge pg, e8
    Dim e9(3) As Double
    e9(0) = 4.25: e9(1) = 4.96 e9(2) = 4.25: e9(3) = 4.7
    Edge pg, e9
    Dim e10(3) As Double
    e10(0) = 4.25: e10(1) = 4.26 e10(2) = 4.25: e10(3) = 3.87
    Edge pg, e10
    Dim e11(7) As Double
    e11(0) = 3.2: e11(1) = 3.42 e11(2) = 1.1: e11(3) = 3.42 e11(4) = 1.1: e11(5) = 7.15 e11(6) = 3.1: e11(7) = 7.15
    Edge pg, e11
    Dim e12(3) As Double
    e12(0) = 4.25: e12(1) = 2.97 e12(2) = 4.25: e12(3) = 2.64
    Edge pg, e12
    Dim e13(3) As Double
    e13(0) = 4.25: e13(1) = 2.2 e13(2) = 4.25: e13(3) = 1.96
    Edge pg, e13
    Dim e14(3) As Double
    e14(0) = 4.25: e14(1) = 1.52 e14(2) = 4.25: e14(3) = 1.29
    Edge pg, e14
    Lbl pg, 5.47, 7.4, "是"
    Lbl pg, 4.4, 6.45, "否"
    Lbl pg, 1.28, 3.64, "是"
    Lbl pg, 4.4, 2.82, "否"
    Note pg, 4.25, 0.42, "说明：n 为数值位数，本实验 n = 4，共累加并右移 4 次"
End Sub

Sub MakeDivOn(doc As Document)
    Dim pg As Page
    Set pg = NewPage(doc)
    Oval pg, 4.25, 10.45, 1.1, 0.42, "开始"
    RRect pg, 4.25, 9.68, 3.4, 0.44, "输入 X、Y（各 1 位符号位 + 4 位数值位）"
    RRect pg, 4.25, 8.92, 3.8, 0.44, "Qs ← Xs ⊕ Ys，Rs ← Xs；取绝对值 |X|、|Y|"
    RRect pg, 4.25, 8.24, 3.4, 0.44, "R ← |X|（双符号位），i ← 0"
    RRect pg, 4.25, 7.52, 3.4, 0.44, "R ← R - |Y|（加 [-|Y|]补）"
    Diam pg, 4.25, 6.45, 2.3, 0.9, "R ≥ 0？"
    RRect pg, 6.7, 6.45, 1.5, 0.44, "上商 1"
    RRect pg, 4.25, 5.32, 3.5, 0.44, "上商 0，R ← R + |Y|（恢复余数）"
    RRect pg, 4.25, 4.52, 3.0, 0.44, "R 左移 1 位，i ← i + 1"
    Diam pg, 4.25, 3.48, 2.3, 0.9, "i = n+1？"
    RRect pg, 4.25, 2.44, 3.9, 0.44, "拼接符号：Q ← Qs.商，R ← Rs.余数"
    RRect pg, 4.25, 1.76, 2.4, 0.44, "输出商 Q、余数 R"
    Oval pg, 4.25, 1.08, 1.1, 0.42, "结束"
    Dim e1(3) As Double
    e1(0) = 4.25: e1(1) = 10.24 e1(2) = 4.25: e1(3) = 9.9
    Edge pg, e1
    Dim e2(3) As Double
    e2(0) = 4.25: e2(1) = 9.46 e2(2) = 4.25: e2(3) = 9.14
    Edge pg, e2
    Dim e3(3) As Double
    e3(0) = 4.25: e3(1) = 8.7 e3(2) = 4.25: e3(3) = 8.46
    Edge pg, e3
    Dim e4(3) As Double
    e4(0) = 4.25: e4(1) = 8.02 e4(2) = 4.25: e4(3) = 7.74
    Edge pg, e4
    Dim e5(3) As Double
    e5(0) = 4.25: e5(1) = 7.3 e5(2) = 4.25: e5(3) = 6.9
    Edge pg, e5
    Dim e6(3) As Double
    e6(0) = 5.4: e6(1) = 6.45 e6(2) = 5.95: e6(3) = 6.45
    Edge pg, e6
    Dim e7(3) As Double
    e7(0) = 4.25: e7(1) = 6.0 e7(2) = 4.25: e7(3) = 5.54
    Edge pg, e7
    Dim e8(5) As Double
    e8(0) = 6.7: e8(1) = 6.23 e8(2) = 6.7: e8(3) = 4.52 e8(4) = 5.75: e8(5) = 4.52
    Edge pg, e8
    Dim e9(3) As Double
    e9(0) = 4.25: e9(1) = 5.1 e9(2) = 4.25: e9(3) = 4.74
    Edge pg, e9
    Dim e10(3) As Double
    e10(0) = 4.25: e10(1) = 4.3 e10(2) = 4.25: e10(3) = 3.93
    Edge pg, e10
    Dim e11(7) As Double
    e11(0) = 3.1: e11(1) = 3.48 e11(2) = 1.1: e11(3) = 3.48 e11(4) = 1.1: e11(5) = 7.52 e11(6) = 2.55: e11(7) = 7.52
    Edge pg, e11
    Dim e12(3) As Double
    e12(0) = 4.25: e12(1) = 3.03 e12(2) = 4.25: e12(3) = 2.66
    Edge pg, e12
    Dim e13(3) As Double
    e13(0) = 4.25: e13(1) = 2.22 e13(2) = 4.25: e13(3) = 1.98
    Edge pg, e13
    Dim e14(3) As Double
    e14(0) = 4.25: e14(1) = 1.54 e14(2) = 4.25: e14(3) = 1.29
    Edge pg, e14
    Lbl pg, 5.66, 6.7, "是"
    Lbl pg, 4.4, 5.77, "否"
    Lbl pg, 1.28, 3.7, "是"
    Lbl pg, 4.4, 2.86, "否"
    Note pg, 4.25, 0.42, "说明：共做 n+1 次；最后一次不左移，若末位商 0 需恢复余数；小数余数再右移 n 位"
End Sub

Sub MakeAll()
    Dim doc As Document
    Set doc = Application.Documents.Add("")
    MakeMultOn doc
    doc.SaveAs OutDir() & "实验2-原码一位乘法流程图.vsdx"
    doc.Close
    Dim doc2 As Document
    Set doc2 = Application.Documents.Add("")
    MakeDivOn doc2
    doc2.SaveAs OutDir() & "实验2-原码恢复余数除法流程图.vsdx"
    doc2.Close
    Application.Documents.Open OutDir() & "实验2-原码一位乘法流程图.vsdx"
End Sub