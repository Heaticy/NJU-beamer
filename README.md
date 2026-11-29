# NJU-Beamer

NJU-Beamer 是一套南京大学风格的 LaTeX Beamer 主题、模板和完整示例仓库，适合课程讲义、组会汇报、开题与中期答辩。版式体系沿用 [VSP-Beamer](https://github.com/Heaticy/vsp-beamer)：`make + latexmk + XeLaTeX` 构建、16:9 页面、统一的章节页、标题层级、紧凑页脚与提示框接口；配色以南京大学紫（`#5C0F56`，CMYK 50/100/0/40）和金色点缀为基础，并提供由学校官方 PPT 模板改编的十款配色与版式。

![经典风格](docs/preview/classic.png)

![炫技风格](docs/preview/showcase.png)

![120 周年校庆系列](docs/preview/anniversary.png)

![2024 奋进系列](docs/preview/fenjin.png)

成品 PDF 见 [Releases](https://github.com/Heaticy/NJU-beamer/releases)。

## 主题

十四款主题共用 `themes/beamerthemeNJUBase.sty`，接口完全相同；文稿只改一行 `\usetheme{...}` 即可切换风格。其中 `nju-120-*` 与 `nju-2024-*` 的视觉素材来自学校官方 PPT，正文、标题和图表仍是原生 LaTeX。

| 主题 | 系列 | 正文背景 | 封面 | 页脚 |
| --- | --- | --- | --- | --- |
| `nju` | 基础 | 北大楼剪影、校训 | 斜切紫色块 + 校名 | 页码 |
| `nju-plain` | 基础 | 无 | 斜切紫色块 + 校名 | 三格信息栏 |
| `nju-report` | 基础 | 无 | 居中紫色标题块 | 三格信息栏 |
| `nju-showcase` | 基础 | 校徽水印 | 渐变封面 + 彩带 | 进度条 + 页码 |
| `nju-120-zhu` | 120 周年 | 白底银杏、北大楼剪影 | 朱红渐变 + 校庆标识 | 三格信息栏 + 页码 |
| `nju-120-zi` | 120 周年 | 白底银杏、北大楼剪影 | 紫色渐变 + 校庆标识 | 三格信息栏 + 页码 |
| `nju-120-hai` | 120 周年 | 白底银杏、北大楼剪影 | 深蓝校园夜景 | 三格信息栏 + 页码 |
| `nju-120-tian` | 120 周年 | 白底银杏、北大楼剪影 | 天青校园夜景 | 三格信息栏 + 页码 |
| `nju-120-qing` | 120 周年 | 白底银杏、北大楼剪影 | 白底 + 校园照片带 | 三格信息栏 + 页码 |
| `nju-120-teng` | 120 周年 | 白底银杏、北大楼剪影 | 深绿校园照片 | 三格信息栏 + 页码 |
| `nju-2024-red` | 2024 奋进 | 红色页眉带、白色正文 | 红色校园照片 | 三格信息栏 + 页码 |
| `nju-2024-green` | 2024 奋进 | 绿色页眉带、白色正文 | 绿色校园照片 | 三格信息栏 + 页码 |
| `nju-2024-blue` | 2024 奋进 | 蓝色页眉带、白色正文 | 蓝色校园照片 | 三格信息栏 + 页码 |
| `nju-2024-yellow` | 2024 奋进 | 金色页眉带、白色正文 | 金色校园照片 | 三格信息栏 + 页码 |

## 支持范围与依赖

仅维护 Linux，Ubuntu/Debian 为验证基线。

- GNU Make、TeX Live 2022+（XeLaTeX、Beamer、CTeX、TikZ、tcolorbox、tabularray、`latexmk`）
- 西文 Latin Modern，中文系统字体 Noto CJK SC
- 重新生成矢量素材时需要 `njuvisual`（TeX Live 自带）和 `pdfseparate`
- 重新提取 PPT 素材时需要 `python3`、`python-pptx`、`Pillow`，并把原始 PPTX 放在仓库根目录

```bash
sudo apt install make latexmk texlive-xetex texlive-lang-chinese texlive-latex-extra \
  fonts-noto-cjk mupdf-tools poppler-utils imagemagick jq
```

## 使用

```bash
make                     # 构建全部模板和 practice 到 build/
make check               # 严格检查：溢出、缺字、字体与宏包警告 + PDF 视觉审计
make render INPUT=templates/nju.tex OUTPUT=/tmp/nju.pdf
make list                # 列出参与构建的文稿
make assets              # 由 assets-src/nju-assets.tex 重新生成矢量素材
make clean
```

最小文稿：

```latex
\documentclass[aspectratio=169,10pt]{beamer}
\usepackage[UTF8,fontset=none]{ctex}
\usetheme{nju}            % 任意一款主题，例如 nju-120-zi 或 nju-2024-blue

\title{报告标题}
\subtitle{副标题}
\NJUsetspeaker[汇报人]{姓名}{南京大学 \quad 某某学院}
\NJUsetupfootline{课程或会议}{2026}{姓名}
\date{2026年11月}

\begin{document}
\NJUtitleframe
\section{第一部分}
\begin{frame}{页面标题}
  正文。
\end{frame}
\NJUendframe[谢谢！]{敬请批评指正}
\end{document}
```

通过仓库 Makefile 构建时会自动设置 `TEXINPUTS`，文稿中不需要写主题或素材的绝对路径。

## 接口

| 接口 | 作用 |
| --- | --- |
| `\NJUtitleframe` / `\NJUendframe[标题]{副标题}` | 封面页 / 结束页 |
| `\NJUsectionframe{标题}{副标题}` | 手动章节页（`\section` 自动生成章节页） |
| `\NJUsetspeaker[标签]{姓名}{单位}` | 封面汇报人信息 |
| `\NJUsetupfootline{左}{中}{右}` | 页脚三格信息 |
| `njuquote` / `njuquoteblue` / `njuquotered` / `njuquotegreen` / `njuquotegold` / `njuquoteblack` | 提示框：彩色标题压在细线上，正文无底色、无边框 |
| `block` / `alertblock` / `exampleblock` | 标准 Beamer 块，与提示框同一画法 |
| `\NJUstat[颜色]{数字}{标签}{备注}` | 关键数字 |
| `\NJUmark{文字}` / `\NJUchip[颜色]{文字}` | 荧光笔高亮 / 胶囊标签 |
| `\NJUsteps{a,b,c}` / `\NJUmeter[颜色]{比例}{标签}{数值}` | 箭头流程条 / 进度条 |
| `\alert{...}` | 主题色加粗；`\textbf` 保持标准加粗 |
| `\code{...}`、`Code`、`Figure`、`Table` | 行内代码、代码块、带小标题的图表 |

## 目录

```text
themes/          共享主题 beamerthemeNJUBase.sty、2 个改编实现与 14 个主题入口
templates/       14 份完整、可直接编辑的模板
practice/        内容型示例：Midterm-Defense-LiAnode（硕士中期答辩，nju 与 nju-showcase 两版）
shared-assets/   运行时素材：矢量校徽/校名/校训/北大楼，以及 pptx/ 下由官方 PPT 提取的装饰图
assets-src/      素材源文件 nju-assets.tex 与 pptx-*.json 提取清单（含 SHA-256）
scripts/         素材生成、PPT 素材提取、发布检查、PDF 视觉审计
```

### 由 PPT 改编的主题

`nju-120-*` 与 `nju-2024-*` 的封面、章节页、正文页眉和结束页素材由学校官方 PPT 的装饰图层提取，原始 PPTX 文件不随仓库分发：

```bash
python3 scripts/extract-pptx-120.py     # 读取根目录的 6 份 120 周年 PPT
python3 scripts/extract-pptx-2024.py    # 读取根目录的 4 份 2024 奋进版 PPT
```

两个脚本只提取图片、渐变和几何装饰，不把页面截成图片；标题、正文、公式、表格和页脚全部由 LaTeX 排版，可搜索、可编辑、可替换。提取结果和来源哈希记录在 `assets-src/pptx-120.json` 与 `assets-src/pptx-2024.json`。

## License

源代码与原创文档使用 [MIT License](LICENSE)。南京大学名称、校徽、校名书法、校训、建筑形象以及由官方 PPT 提取的装饰素材不由 MIT 重新授权，边界见 [THIRD_PARTY_ASSETS.md](THIRD_PARTY_ASSETS.md)。
