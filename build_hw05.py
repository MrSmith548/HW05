# -*- coding: utf-8 -*-
"""生成《作业5：UNIX/Linux 命令与文件处理》Notebook。

学号 20244081132 / 姓名 唐林。
用 conda(hw04) + Git Bash 的 GNU 命令，通过 subprocess 完成题目。
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {
    "display_name": "Python (hw04)",
    "language": "python",
    "name": "hw04",
}
nb.metadata["language_info"] = {"name": "python", "version": "3.13"}

cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))


# ---------------- 封面 ----------------
md("""
# 作业 5：UNIX/Linux 命令与文件处理

**学号**：20244081132　　**姓名**：唐林　　**完成日期**：2026-12-01

这次作业说是在 UNIX/Linux 里做文件处理，但我这台 Windows 机器的 WSL 被安全策略拦住了，装不了。所以退一步，用 **conda 环境 + Git Bash 自带的 GNU 命令**（split / wc / grep / sed / cat 这些）来做，统一通过 Python 的 `subprocess` 调用。对作业来说命令和结果都一样，就是把"在终端敲"换成了"在 Python 里调"。

下面按顺序做三件事：① 下载小说并切分统计；② 用 grep/sed 处理包含 Mountains 的行；③ 写一个 shell 脚本按行号取内容。每一步都把运行结果贴出来。
""")

# ---------------- 代码单元 1：身份 ----------------
md("""
## 0. 先改学号、记录环境

按要求把第一个代码框里的学号改成自己的，顺便打印一下当前 conda 环境和机器指纹。机器指纹用计算机名、架构、系统和 MAC 地址拼起来做 SHA-256，取前 16 位，和学号拼成 RUN_ID——老师用它区分是谁在哪台机器上跑的。
""")

code('''
import hashlib
import os
import platform
import uuid

# 修改为自己的学号
STUDENT_ID = 20244081132
STUDENT_NAME = "唐林"

CONDA_ENV = os.environ.get("CONDA_DEFAULT_ENV", "base")
print(f"[Conda 环境] {CONDA_ENV}")

MACHINE_FP = hashlib.sha256(
    f"{platform.node()}|{platform.machine()}|{platform.system()}|{uuid.getnode()}".encode()
).hexdigest()[:16]

RUN_ID = f"{STUDENT_ID}-{MACHINE_FP}"
print(f"[学号]     {STUDENT_ID}")
print(f"[姓名]     {STUDENT_NAME}")
print(f"[机器指纹] {MACHINE_FP}")
print(f"[RUN_ID]   {RUN_ID}")
''')

# ---------------- 代码单元 2：环境准备（含 # bonjour） ----------------
md("""
## 环境准备

因为不是直接在 Linux 终端里敲命令，我先写一个小工具 `run()`：它用 `subprocess` 调 `bash -c` 执行命令，把 stdout/stderr 和退出码都带回来并直接打印。这样后面每个代码框只要写 shell 命令就行，跟在终端里操作差不多。

> 提交说明里要求：按代码单元顺序数，**第二个代码单元**要留一行 `# bonjour` 注释。就放在这一格开头。
""")

code('''
# bonjour
import re
import shlex
import subprocess

BASH = r"C:\\Users\\Administrator\\.workbuddy\\binaries\\PortableGit\\versions\\1.3.0\\bin\\bash.exe"
WORKDIR = os.getcwd()

# 把 wget 和 Git Bash 的 GNU 命令目录放到 PATH 前面
BIN = "/c/Users/Administrator/WorkBuddy/2026-11-24-16-38-21/HW05作业/bin"
GNU = "/c/Users/Administrator/.workbuddy/binaries/PortableGit/versions/1.3.0/usr/bin"
ENV = dict(os.environ)
ENV["PATH"] = BIN + ":" + GNU + ":" + ENV.get("PATH", "")


def run(cmd):
    """在 WORKDIR 里执行一条 shell 命令，打印输出并返回结果。"""
    if isinstance(cmd, str):
        args = [BASH, "-c", cmd]
    else:
        args = [BASH, "-c", " ".join(shlex.quote(str(x)) for x in cmd)]
    p = subprocess.run(
        args, cwd=WORKDIR, env=ENV,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if p.stdout:
        print(p.stdout, end="" if p.stdout.endswith("\\n") else "\\n")
    if p.stderr:
        print("[stderr]", p.stderr, end="" if p.stderr.endswith("\\n") else "\\n")
    return {"stdout": p.stdout, "stderr": p.stderr, "returncode": p.returncode}


print("工作目录：", WORKDIR)
run("wget --version | head -1")
run("echo 'shell 就绪'")
''')

# ---------------- 一、文件分割与统计 ----------------
md("""
---

## 一、文件分割与统计

### 1. 下载 Moby Dick

题目给的链接是 GitHub 的 blob 页面，直接 wget 下来会是网页而不是小说正文，所以我换成对应的 `raw.githubusercontent.com` 地址，保存成 `mobydick.txt`。下完用 `wc -l` 看看行数对不对。
""")

code('''
url = "https://raw.githubusercontent.com/KDDing/KDDing.github.io/main/books/data_analysis_slides/moby.txt"
r = run(["wget", "-q", "-O", "mobydick.txt", url])
print("wget 退出码：", r["returncode"])
assert r["returncode"] == 0, "下载失败"

r = run(["wc", "-l", "mobydick.txt"])
lines = int(r["stdout"].split()[0])
assert lines > 0
''')

md("""
### 2. 默认方式 split

`split mobydick.txt` 不加参数的话，默认每 1000 行切一个小文件，文件名依次是 xaa、xab、xac…… 切完用 `wc -l` 数一下前几个小文件，确认每行数都是 1000（最后一个可能不足）。
""")

code('''
# 先清掉上次运行可能留下的切分文件，保证结果干净
for f in os.listdir(WORKDIR):
    if re.fullmatch(r"x[a-z]{2}", f) or f.startswith("part-"):
        os.remove(os.path.join(WORKDIR, f))

run("split mobydick.txt")
run("ls x??")
print("前三个小文件的行数：")
run("wc -l xaa xab xac")
''')

md("""
### 3. 统计原文件和各小文件的行数

把所有切出来的小文件一起 `wc -l`，最后那个 `total` 应该和原文件行数一致（22655），这样能验证切分没丢行。顺带也看一下前几个小文件各自的行数。
""")

code('''
print("前 5 个小文件各自的行数：")
run("wc -l xaa xab xac xad xae")

print("\\n所有小文件行数之和：")
r = run("wc -l x?? | tail -1")
total_line = r["stdout"].strip()
assert str(lines) in total_line, f"切分后行数对不上：{total_line}"
print("自检通过：所有小文件加起来 =", total_line, "，与原文件行数一致")
''')

md("""
### 4. 换前缀 part- 再切一次

这次给 `split` 加上前缀参数，输出文件就叫 part-aa、part-ab…… 然后用 `part-*` 通配符列出来。
""")

code('''
run("split mobydick.txt part-")
run("ls part-*")
''')

# ---------------- 二、自动化文本处理 ----------------
md("""
---

## 二、自动化文本处理

### 1. grep 找出含 Mountains 的行

小说里出现 "Mountains" 的行一共 6 行，用 `grep` 筛出来重定向到 `mobydick.Lines-with-Mountains.txt`。
""")

code('''
run("grep 'Mountains' mobydick.txt > mobydick.Lines-with-Mountains.txt")
r = run("wc -l mobydick.Lines-with-Mountains.txt")
n_mountains = int(r["stdout"].split()[0])
print("含 Mountains 的行数：", n_mountains)
assert n_mountains == 6
''')

md("""
### 2. echo 提示 + cat 显示

按题目要求，先用 `echo` 打一行提示，再用 `cat` 把刚存的文件内容显示出来。
""")

code('''
run('echo "Lines with Mountains:"')
run("cat mobydick.Lines-with-Mountains.txt")
''')

md("""
### 3. sed 把 Mountains 替换成 Hills

用 `sed 's/Mountains/Hills/g'` 做全局替换，结果存到 `mobydick.Lines-with-Hills.txt`。加 `g` 是因为同一行里可能出现不止一次。
""")

code('''
run("sed 's/Mountains/Hills/g' mobydick.Lines-with-Mountains.txt > mobydick.Lines-with-Hills.txt")
r = run("wc -l mobydick.Lines-with-Hills.txt")
assert int(r["stdout"].split()[0]) == n_mountains
# 顺手验证一下确实替换干净了
r2 = run("grep -c 'Mountains' mobydick.Lines-with-Hills.txt || true")
print("替换后剩余 Mountains 数：", r2["stdout"].strip())
assert "Hills" in run("cat mobydick.Lines-with-Hills.txt")["stdout"]
''')

md("""
### 4. echo 提示 + cat 显示 Hills

同样用 echo + cat 把替换后的结果显示出来，跟上一格对比着看。
""")

code('''
run('echo "Lines with Hills:"')
run("cat mobydick.Lines-with-Hills.txt")
''')

# ---------------- 三、文件行处理 ----------------
md("""
---

## 三、文件行处理：写一个 shell 脚本

最后要新建 `file_row_processing.sh`。它的功能是：从 `rows.txt` 读行号，到 `mobydick.txt` 里把对应行取出来显示，同时统计处理了多少行，最后把结果写进 `post_processing_file.txt`。

脚本里按题目要求：

1. `set -e` —— 任何一条命令返回非零就立刻退出，避免带着错误继续跑；
2. 定义并使用变量 `input_text`、`rows_file`、`output_file`；
3. 用 `while read` 逐行读行号，`sed -n "${n}p"` 取内容，`tee -a` 一边显示一边追加到结果文件，计数器 `count` 统计行数。

我先写脚本文件，再 `cat` 出来确认内容。
""")

code('''
script = r"""#!/usr/bin/env bash
# 有一条命令失败就立刻终止
set -e

input_text="mobydick.txt"
rows_file="rows.txt"
output_file="post_processing_file.txt"

# 先把结果文件清空
: > "$output_file"

count=0
while IFS= read -r n || [ -n "$n" ]; do
    if [ -n "$n" ]; then
        line=$(sed -n "${n}p" "$input_text")
        printf '第 %s 行: %s\\n' "$n" "$line" | tee -a "$output_file"
        count=$((count + 1))
    fi
done < "$rows_file"

printf '共处理 %s 行\\n' "$count" | tee -a "$output_file"
"""

with open(os.path.join(WORKDIR, "file_row_processing.sh"), "w", encoding="utf-8", newline="\\n") as f:
    f.write(script)

run("chmod +x file_row_processing.sh")
print("脚本内容：")
run("cat file_row_processing.sh")
''')

md("""
### 准备 rows.txt 并运行脚本

我挑了 5 个行号：1、100、1000、3000 和 20000，都是能看出内容的行。写好 `rows.txt` 后用 `subprocess` 跑脚本（这里直接调 `bash file_row_processing.sh`，等价于在终端执行），再 `cat` 结果文件并数一下行数，确认脚本输出和文件里的内容一致。
""")

code('''
rows = [1, 100, 1000, 3000, 20000]
with open(os.path.join(WORKDIR, "rows.txt"), "w", encoding="utf-8", newline="\\n") as f:
    f.write("\\n".join(str(x) for x in rows) + "\\n")

print("rows.txt 内容：")
run("cat rows.txt")

print("\\n运行脚本：")
r = run("bash file_row_processing.sh")
assert r["returncode"] == 0, "脚本执行失败"

print("\\n结果文件 post_processing_file.txt：")
run("cat post_processing_file.txt")

print("\\n结果文件行数：")
r = run("wc -l post_processing_file.txt")
result_lines = int(r["stdout"].split()[0])
print("结果文件共", result_lines, "行（%d 条内容 + 1 条统计）" % len(rows))
assert result_lines == len(rows) + 1
print("全部检查通过")
''')

md("""
## 小结

- 用 `wget` 下载了 mobydick.txt（22655 行），`split` 默认切成 1000 行一份的 xaa/xab/…，换前缀后又切出 part-* 文件，`wc -l` 验证了行数没丢。
- 用 `grep` 找出 6 行含 Mountains 的内容，再用 `sed` 全部换成 Hills，并用 echo + cat 显示了前后结果。
- 写了 `file_row_processing.sh`，开启 `set -e`，用三个指定变量按 `rows.txt` 的行号取内容、统计行数并写入 `post_processing_file.txt`；用 subprocess 运行后检查了输出和行数，结果一致。
""")

nb["cells"] = cells
out = r"C:\Users\Administrator\WorkBuddy\2026-11-24-16-38-21\HW05作业\20244081132_唐林_hw05.ipynb"
nbf.write(nb, out)
code_cells = [c for c in cells if c.cell_type == "code"]
print(f"生成 {out}，共 {len(cells)} 单元，其中代码单元 {len(code_cells)} 个")
print("第 2 个代码单元含 # bonjour：", "# bonjour" in code_cells[1].source)
