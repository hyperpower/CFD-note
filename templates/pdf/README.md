# PDF 排版与索引

PDF 模板使用 [zhbook](https://github.com/andy123t/zhbook) 的 `zhbook.cls`
（上游提交 `c2e0e5529376caff0375a28696678347df78c2ee`），许可证见同目录
`LICENSE.zhbook`。本地类文件仅调整了单面排版时的页眉设置。
模板使用 A4 纸张、四边 25 mm 页边距、12 pt 正文和 `setspace` 的 1.5 倍行距。
中文宋体和黑体分别使用项目 `fonts/` 中的 Noto Serif SC 和 Noto Sans SC 的
Regular、Bold TTF 文件；楷体和仿宋仍使用 TeX Live 的 Fandol 字体。英文正文使用
Noto Serif SC 的 Regular、Bold，英文斜体使用对应字体的倾斜效果。字体路径相对
于 `build/pdf/source/`，数学字体沿用现有设置。绘图字体单独配置。

章标题（第一级）及其数字和英文使用 Noto Sans SC Bold；节和小节（二、三级）
使用 Noto Sans SC SemiBold，从子小节（第四级）起使用 Noto Serif SC SemiBold。
正文层级编号规则不变。

图片图注的中文、英文和编号使用 Noto Sans SC Regular；图注中的数学公式仍由数学字体排版。
页眉文字使用项目字体 Fangzheng-FangSong.TTF，页眉线与正文区域等宽；页码位于页脚居中，两侧有短横线，数字使用 Noto Serif SC Regular。章首页使用无页眉线的页式，但保留页脚页码。

运行 `python make.py pdf`：构建器处理文章和图片，将模板与类文件放入
`build/pdf/source/`，再由 `latexmk` 调用 XeLaTeX 等 TeX Live 自带工具，最后
将 PDF 复制到 `build/pdf/CFD-note.pdf`。若目标 PDF 被阅读器占用，请关闭该文件后重试。

使用 `python make.py pdf --open` 时，PDF 由 Sumatra PDF 打开。程序会在 PATH 和
Windows 常见安装目录中查找；如安装在其他位置，可将环境变量 `SUMATRA_PDF` 设为
`SumatraPDF.exe` 的完整路径。

索引使用标准 `makeidx` 宏包和 TeX Live 自带的 `makeindex`，不需要安装
`zhmakeindex`。在正文中按以下形式标记词条，前面的拼音用于排序，后面的中文用于显示：

```tex
有限体积法\index{youxian tijifa@有限体积法}
```

`latexmk` 检测到词条后会运行 `makeindex`，并重新编译以生成索引。拼音排序键需
手工填写；相同排序键可以用 `!` 添加子词条。没有索引词条时不会产生索引页。
