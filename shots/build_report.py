# -*- coding: utf-8 -*-
"""基于实验报告模板生成 HW05 实验报告，保留封面格式，插入真实运行截图。"""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

TPL = r"C:\Users\Administrator\Downloads\实验报告模板 (9).docx"
OUT = r"C:\Users\Administrator\WorkBuddy\2026-11-24-16-38-21\HW05作业\20244081132_唐林_hw05实验报告.docx"
SHOTS = r"C:\Users\Administrator\WorkBuddy\2026-11-24-16-38-21\HW05作业\shots"

doc = Document(TPL)
body = doc.element.body

# 删除封面之后（第一个 Heading1 “一、实验目的” 起）的所有元素，保留 sectPr
children = list(body.iterchildren())
cut = None
for i, el in enumerate(children):
    texts = el.findall('.//' + qn('w:t'))
    t = ''.join(x.text or '' for x in texts)
    if t.strip() == '一、实验目的':
        cut = i
        break
assert cut is not None
for el in children[cut:]:
    if el.tag == qn('w:sectPr'):
        continue
    body.remove(el)

# 工具函数：追加段落（用模板已有样式）
def para(text='', style=None, bold=False, size=None, align=None, indent=False):
    p = doc.add_paragraph(style=style)
    if text:
        r = p.add_run(text)
        if bold: r.bold = True
        if size: r.font.size = Pt(size)
    if align is not None: p.alignment = align
    if indent:
        p.paragraph_format.left_indent = Pt(21)
    return p

def h1(text): return para(text, style='Heading 1')
def h3(text): return para(text, style='Heading 3', bold=True, size=16)

def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    p.add_run(text)
    return p

def set_cell_border(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn('w:tcBorders'))
    if borders is None:
        borders = doc.element.makeelement(qn('w:tcBorders'), {})
        tcPr.append(borders)
    for edge in ('top', 'left', 'bottom', 'right'):
        tag = qn('w:' + edge)
        el = borders.find(tag)
        if el is None:
            el = doc.element.makeelement(tag, {})
            borders.append(el)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '6')
        el.set(qn('w:color'), '808080')


def add_table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Normal Table'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell in t.rows[0].cells:
        set_cell_border(cell)
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ''
        r = hdr[i].paragraphs[0].add_run(h)
        r.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = str(v)
            set_cell_border(cells[i])
    return t

def add_shot(name, caption, width_in=6.0, max_height_in=6.0):
    from PIL import Image as PILImage
    img = PILImage.open(os.path.join(SHOTS, name))
    ratio = img.height / img.width
    h = width_in * ratio
    if h > max_height_in:
        h = max_height_in
        width_in = h / ratio
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(os.path.join(SHOTS, name), width=Inches(width_in))
    cp = para(caption, align=WD_ALIGN_PARAGRAPH.CENTER)
    for r in cp.runs:
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(0x40, 0x40, 0x40)
    return p

# ============ 一、实验目的 ============
h1('一、实验目的')
para('理解 UNIX/Linux 常用文件处理命令（wget、split、wc、grep、sed、cat）的基本用法，能够通过 Python 的 subprocess 模块在 Jupyter Notebook 中调用 Shell 命令与脚本。')
para('掌握用 split 按行切分大文件、用 wc 统计行数的方法，并能够用行数合计验证切分过程没有丢失数据。')
para('学会用 grep 筛选指定内容、用 sed 做批量文本替换，并用输出重定向与追加保存处理结果。')
para('掌握编写简单 Shell 脚本的方法：开启 set -e 错误处理、定义并使用变量、按行号从大文件中提取内容并统计处理行数。')

# ============ 二、实验环境 ============
h1('二、实验环境')
para('操作系统与运行环境：Windows 11 主机，conda 环境 hw04（Python 3.13.18）。本机 WSL 被安全策略禁用，因此没有使用 WSL，而是改用 Git Bash 提供的 GNU 命令（split、wc、grep、sed、cat），在 Notebook 中通过 subprocess 调用 bash -c 执行；命令与运行结果和在 Linux 中一致。')
para('辅助工具：GNU Wget 1.25.0（下载到 HW05作业/bin/wget.exe，用于题目要求的 wget 下载）；Jupyter 内核 hw04（display name “Python (hw04)”）。')
para('数据源：https://raw.githubusercontent.com/KDDing/KDDing.github.io/main/books/data_analysis_slides/moby.txt ，保存为 mobydick.txt，共 22655 行。题目给出的 GitHub blob 页面直接下载会得到网页，因此改用对应的 raw 地址。')
para('使用文件：mobydick.txt（小说正文）；rows.txt（待处理行号）；file_row_processing.sh（Shell 脚本）；post_processing_file.txt（脚本结果）。')
para('提交文件：20244081132_唐林_hw05.ipynb（12 个代码单元，按 conda hw04 内核全新运行，零报错），第二个代码单元含题目要求的 # bonjour 注释。')

# ============ 三、实验步骤 ============
h1('三、实验步骤')
para('1. 身份与环境记录：在第一个代码单元把学号改成 20244081132，打印 conda 环境、机器指纹与 RUN_ID；第二个代码单元写入 # bonjour 注释，并定义 run() 工具函数，用 subprocess 调用 bash -c 执行后续所有 Shell 命令。')
para('2. 下载小说：用 wget 从 raw 地址下载 mobydick.txt，用 wc -l 统计得到 22655 行。')
para('3. 默认切分：执行 split mobydick.txt，生成 xaa、xab、…、xaw 共 23 个小文件，每个默认 1000 行（最后一个不足）；用 wc -l 检查前几个文件，并统计所有小文件行数之和是否等于原文件行数。')
para('4. 指定前缀切分：再次执行 split mobydick.txt part-，生成 part-aa、part-ab、…，用 ls part-* 列出全部文件。')
para('5. 文本筛选：用 grep "Mountains" mobydick.txt > mobydick.Lines-with-Mountains.txt 保存命中行，再用 echo 打印提示、cat 显示内容，共 6 行。')
para('6. 文本替换：用 sed "s/Mountains/Hills/g" 把上一步结果中的 Mountains 全部替换为 Hills，保存到 mobydick.Lines-with-Hills.txt，并用 echo + cat 显示；检查替换后不再含 Mountains。')
para('7. Shell 脚本：编写 file_row_processing.sh，首行 set -e 开启错误处理，定义 input_text、rows_file、output_file 三个变量，用 while read 逐行读取 rows.txt 的行号，用 sed -n "${n}p" 提取对应行，通过 tee -a 一边显示一边写入 post_processing_file.txt，最后统计处理行数。用 subprocess 运行脚本并检查输出文件。')

# ============ 四、代码示例 ============
h1('四、代码示例')
para('关键实现代码（Python subprocess + Shell）', bold=True)
para('1. 用 subprocess 执行 Shell 命令的 run() 函数：')
add_table(['代码'], [[
    'def run(cmd):\n'
    '    args = [BASH, "-c", cmd] if isinstance(cmd, str) else \\\n'
    '           [BASH, "-c", " ".join(shlex.quote(str(x)) for x in cmd)]\n'
    '    p = subprocess.run(args, cwd=WORKDIR, env=ENV,\n'
    '                      capture_output=True, text=True,\n'
    '                      encoding="utf-8", errors="replace")\n'
    '    return p.stdout, p.stderr, p.returncode']])
para('2. 下载、切分与行数统计：')
add_table(['代码'], [[
    'wget -q -O mobydick.txt <raw-url>\n'
    'wc -l mobydick.txt            # 22655\n'
    'split mobydick.txt            # xaa, xab, ... 默认 1000 行\n'
    'wc -l x?? | tail -1           # 22655 total\n'
    'split mobydick.txt part-      # part-aa, part-ab, ...']])
para('3. grep 筛选与 sed 替换：')
add_table(['代码'], [[
    'grep "Mountains" mobydick.txt > mobydick.Lines-with-Mountains.txt\n'
    'echo "Lines with Mountains:"\n'
    'cat mobydick.Lines-with-Mountains.txt\n'
    'sed "s/Mountains/Hills/g" mobydick.Lines-with-Mountains.txt \\\n'
    '    > mobydick.Lines-with-Hills.txt\n'
    'echo "Lines with Hills:"\n'
    'cat mobydick.Lines-with-Hills.txt']])
para('4. file_row_processing.sh 核心逻辑：')
add_table(['代码'], [[
    '#!/usr/bin/env bash\n'
    'set -e\n'
    'input_text="mobydick.txt"\n'
    'rows_file="rows.txt"\n'
    'output_file="post_processing_file.txt"\n'
    ': > "$output_file"\n'
    'count=0\n'
    'while IFS= read -r n || [ -n "$n" ]; do\n'
    '    if [ -n "$n" ]; then\n'
    '        line=$(sed -n "${n}p" "$input_text")\n'
    '        printf "第 %s 行: %s\\n" "$n" "$line" | tee -a "$output_file"\n'
    '        count=$((count + 1))\n'
    '    fi\n'
    'done < "$rows_file"\n'
    'printf "共处理 %s 行\\n" "$count" | tee -a "$output_file"']])
para('完整可运行代码见附件 20244081132_唐林_hw05.ipynb。')

# ============ 五、实验结果 ============
h1('五、实验结果')
h3('5.1 身份信息与运行环境')
para('Notebook 在 conda hw04 环境全新内核运行，第一代码单元输出学号、姓名、Conda 环境和 RUN_ID；第二代码单元含 # bonjour 注释，并定义 run() 工具函数。12 个代码单元全部执行成功。')
add_shot('shot1_identity.png', '图 1  身份信息、conda 环境与 run() 工具函数（真实运行输出）')

h3('5.2 文件下载与切分统计')
para('wget 下载 mobydick.txt 成功，wc -l 得到 22655 行；默认 split 生成 23 个小文件（xaa~xaw），每个 1000 行，所有小文件行数合计 22655，与原文件一致，说明切分没有丢行。')
add_table(['文件', '行数', '说明'], [
    ['mobydick.txt', '22655', '原始小说文件'],
    ['xaa / xab / xac', '各 1000', '默认 split 的前三个小文件'],
    ['xaa~xaw 合计', '22655', '全部 23 个小文件行数之和'],
    ['part-aa~part-aw', '共 23 个', '指定前缀 part- 的切分结果'],
])
add_shot('shot2a_split.png', '图 2  split 切分行数统计与 part-* 文件列表（真实运行输出）')

h3('5.3 grep 与 sed 文本处理')
para('grep 找出 6 行包含 Mountains 的内容并保存；sed 把这 6 行中的 Mountains 全部替换为 Hills，替换后文件中不再出现 Mountains。echo + cat 分别显示了替换前后的内容。')
add_shot('shot2b_grep_sed.png', '图 3  grep 筛选与 sed 替换前后的运行结果（真实运行输出）')

h3('5.4 Shell 脚本运行结果')
para('rows.txt 写入 1、100、1000、3000、20000 五个行号；用 subprocess 运行 file_row_processing.sh 后，脚本逐行提取了对应内容并输出“共处理 5 行”，结果文件 post_processing_file.txt 共 6 行（5 条内容 + 1 条统计），与预期一致。')
add_shot('shot3_script.png', '图 4  file_row_processing.sh 运行结果与结果文件内容（真实运行输出）')

h3('5.5 验证结果')
para('全部 12 个代码单元零报错，Notebook 中每一题都带有运行结果或断言自检；关键断言包括：wget 退出码为 0、小文件行数合计等于原文件行数、Mountains 命中 6 行、替换后无残留、结果文件行数等于处理行数 + 1，全部通过。')

# ============ 六、问题与解决 ============
h1('六、问题与解决')
para('Windows 上用 subprocess 执行 bash 命令时，shell=True 会默认传入 /c 参数给 bash，导致 “/c: Is a directory” 错误。')
para('   解决：不使用 shell=True，改为 subprocess.run([BASH, "-c", cmd])，显式用 bash -c 执行字符串命令；列表参数用 shlex.quote 转义。', indent=True)
para('Python 的 open(..., "w") 在 Windows 下默认写入 CRLF 换行，Shell 脚本和 rows.txt 中的行因此带 \\r，sed -n "${n}p" 会报 “unknown command”。')
para('   解决：写脚本和 rows.txt 时指定 newline="\\n"，强制使用 LF 换行。', indent=True)
para('最初用 wc -l 同时统计原文件和几个小文件，得到的 total 是“原文件 + 小文件”的总和，误以为切分行数不对。')
para('   解决：验证切分是否丢行时只统计小文件（wc -l x?? | tail -1），再与原文件行数比较。', indent=True)
para('机器无法使用 WSL（被安全策略禁用），conda 官方源也连不上，无法新建独立的 hw05 环境。')
para('   解决：复用已验证过的 conda 环境 hw04（Python 3.13.18），用 Git Bash 的 GNU 命令完成题目，Notebook 第一代码单元显示 [Conda 环境] hw04。', indent=True)

# ============ 七、实验总结 ============
h1('七、实验总结')
para('本次实验用 wget 下载了 Moby Dick 小说（22655 行），用 split 完成默认切分和指定前缀切分，并用 wc -l 验证切分前后行数一致；用 grep 和 sed 完成了指定内容的筛选与批量替换，并用 echo + cat 显示了处理结果；最后编写了 file_row_processing.sh，开启 set -e 错误处理，使用三个指定变量，按 rows.txt 的行号从 mobydick.txt 中提取内容、统计行数并写入结果文件。')
para('通过本次实验，我熟悉了 wget、split、wc、grep、sed、cat 等 UNIX/Linux 命令的用法，理解了重定向与管道在文本处理中的作用，也掌握了用 Python subprocess 调用 Shell 命令和脚本的方法。实验中遇到的 CRLF 换行、bash 参数传递等问题，让我对 Windows 与 Linux 环境差异有了更具体的认识。Notebook 已在 conda hw04 环境全新内核下运行通过，12 个代码单元零报错，结果均已嵌入提交文件。')

doc.save(OUT)
print('SAVED', OUT, os.path.getsize(OUT), 'bytes')
print('paragraphs', len(doc.paragraphs), 'tables', len(doc.tables), 'inline_shapes', len(doc.inline_shapes))
