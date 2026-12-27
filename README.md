# Visio Flowchart Generator

用 Python 直接生成 **形状完全可编辑** 的 Visio `.vsdx` 流程图，不用装 Visio、不用 COM 自动化。

最初用于「计算机组成原理」实验二：原码一位乘法、原码恢复余数除法的算法流程图。四条路线都保留下来，可按需要选用。

## 仓库内容

| 文件 | 做法 |
|---|---|
| `make_vsdx.py` | 用标准库 `zipfile` 从头拼出 vsdx（OpenXML 包），写入 page1.xml 的 Shape / Cell 节点 |
| `make_visio_flowcharts.py` | 另一版构建脚本，形状与连线定义更集中 |
| `gen_vsdx2.py` | 以一份真实 Visio 生成的 `sample.vsdx` 为底版，只替换 page1.xml |
| `gen_vba.py` | 生成供 Visio VBE 导入的 `.bas`（GBK 编码），由 Visio 原生绘制并另存为 vsdx |
| `examples/` | 两张 SVG 成品预览 + 一份可读的 VBA 宏副本 |

## 用法

```
# 路线 A：纯 Python 直接产出 .vsdx
python make_vsdx.py

# 路线 B：需要 sample.vsdx 底版时，放到脚本同目录或设置环境变量
set VSDX_SAMPLE=C:\path\to\sample.vsdx
python gen_vsdx2.py

# 路线 C：生成 VBA 宏（GBK），导入 Visio VBE 后运行 MakeAll
python gen_vba.py
```

VBA 宏把文件保存到用户目录下的 `visio-flowcharts/`，由 `OutDir()` 生成，不含任何硬编码的个人路径。

> `examples/make_flowchart_macro.bas` 是 UTF-8 的可读副本；要直接导入 Visio VBE，请运行 `python gen_vba.py` 生成 GBK 编码版本（中文字符在 VBE 里需要 ANSI/GBK）。

生成的 `.vsdx` 默认被 `.gitignore` 忽略；`examples/` 里的两张 SVG 可直接用浏览器打开预览效果。

## 原理速记

`.vsdx` 本质是一个 zip 包：`visio/pages/page1.xml` 里每个 `<Shape>` 用 `<Cell N="PinX" V="..."/>` 这类节点描述位置、尺寸、填充与文字，用 `<Section N="Geometry">` 描述线段。只要按规范写出这些节点，Visio 打开后每个形状都能单独选中、拖动、改文字，而不是一张死图。


## 隐私说明

本仓库只包含代码与文档，**不包含任何个人数据**。运行时生成的 CSV / 图形文件默认被 `.gitignore` 忽略，请勿把数据文件、日志原文件或包含身份信息的文件提交到公开仓库。

## License

MIT
