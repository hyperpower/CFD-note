# CFD-note

CFD 笔记的正文维护在 content/。同一份 LaTeX 正文生成 PDF 书籍和分章静态网站。请编辑源文件，build/ 下的文件可重新生成。

## 本地构建

使用 Python 3.11 或更新版本。TeX Live 需提供 latexmk、XeLaTeX、ctex、Fandol 字体、make4ht 和 TeX4ht。网页使用 CDN 加载 MathJax 3，浏览器首次显示公式需要网络。

~~~powershell
python -m pip install -e .
python make.py pdf --open
python make.py web --open
python make.py all
python -m unittest discover -s tests
~~~

不带参数默认构建两个目标。每次构建会运行正文引用的 Python 脚本，请只构建可信的项目。

| 目标 | 中间源码 | 最终输出 |
| --- | --- | --- |
| pdf | build/pdf/source/main.tex | build/pdf/CFD-note.pdf |
| web | build/web/source/index.tex | build/web/site/index.html |

发布网站时复制整个 build/web/site/。中间源码中的图片路径相对于 PDF 编译目录或网站根目录。

## 写一篇笔记

1. 在 content/模块/文章/ 新建 index.tex，在同级 figures/ 中放绘图脚本。
2. 将文章目录名加入 contents.toml 对应的 articles 列表。章节顺序由该文件决定。
3. 以 section 开头。正文写公式、引用和图题，版心、图片宽度和字体放在 templates/。参考文献统一维护在 content/references.tex。

~~~latex
\section{Cell geometry}
\label{sec:cell}
\pyfigure{figures/cell.py}{Cell center $x_{i}$}{fig:cell}
See Figure~\ref{fig:cell}.
~~~

~~~python
import matplotlib.pyplot as plt
from plotting import PlotContext

def draw(ctx: PlotContext):
    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1], linewidth=1 if ctx.target == "pdf" else 2)
    ctx.save(fig)
~~~

默认调用 draw(ctx)。同一脚本有多张图时，使用 \pyfigure[function=detail]{figures/cell.py}{Detail}{fig:detail} 调用 detail(ctx)。脚本路径相对当前文章，图标签全书唯一。每个目标内相同脚本和函数只运行一次。

在文章目录的可选 layout.toml 中，使用 [pdf] 下的 max_height 指定单张插图占正文高度的最大比例。默认 0.43，VOF 对流一节采用 0.30。fixed = true 表示图片跟随正文位置。

## 维护入口

- make.py 调度构建。builder/preprocessor.py 解析绘图指令，builder/book.py 按目录绘图并写出中间源码，builder/web.py 检查并整理网站。
- plotting/ 提供 PlotContext 和通用绘图函数。config/plotting/ 分别控制 PDF 和 SVG 的 Matplotlib 默认样式。
- templates/pdf/ 管理书籍排版。templates/web/ 管理 TeX4ht 输入和网页样式。网站按章分页，标准 equation 环境按章连续编号。
- examples/ 保存原始 ENO Beamer 演示稿与 RST 语法示例，不参与构建。原始 Sphinx 版本可由 Git 标签 v0.1-pre-refactor 查阅。

## 数学字体与绘图依赖

PDF 正文通过 XeLaTeX 的 `unicode-math` 使用 Latin Modern Math。项目绘图应通过 `PlotContext.save()` 导出：它使用 Matplotlib 的 PGF 后端和 XeLaTeX 渲染数学公式，确保与正文使用同一字体；导出 SVG 时再通过 `pdftocairo` 将矢量 PDF 转为 SVG。需要 TeX Live 中的 `lm-math`、`unicode-math`、`xeCJK`，以及 `xelatex` 和 `pdftocairo` 命令。Matplotlib 的 `mathtext.fontset: cm` 仅用于绘图过程中的预览和布局测量，最终导出字体由 XeLaTeX 决定。字体切换可能改变公式和标签尺寸，调整图形后应重新检查布局。
