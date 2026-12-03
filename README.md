# HW05：UNIX / Linux 文件与文本处理

唐林 / 20244081132

## 内容

- `20244081132_唐林_hw05.ipynb`：正式 Notebook，已全量运行并嵌入输出。第二个代码单元首行含题目要求的 `# bonjour`。
- `20244081132_唐林_hw05预览.html`：Notebook 的 HTML 预览。
- `20244081132_唐林_hw05实验报告.docx`：按实验报告模板生成的报告，含 4 张真实运行截图。
- `build_hw05.py` / `run_hw05.py`：Notebook 的生成与重跑脚本。
- `file_row_processing.sh`：按行号取行的 shell 脚本（`set -e` + 三个指定变量）。
- `rows.txt`：待处理的行号列表。
- `post_processing_file.txt`：脚本运行结果（5 行内容 + 1 行统计）。
- `mobydick.Lines-with-Mountains.txt` / `mobydick.Lines-with-Hills.txt`：grep 结果及 sed 替换结果。
- `shots/`：实验报告使用的 4 张真实运行截图，以及报告生成脚本 `build_report.py`。

小说原文 `mobydick.txt`、split 切分碎片（`xaa~xaw`、`part-*`）与 `wget.exe` 不在仓库中，运行 Notebook 时会自动重新下载和切分。

## 环境

使用 conda 环境 `hw04`（Python 3.13.18）。这台机器的 WSL 被安全策略禁用，conda 官方源不可达，因此命令通过 Python `subprocess` 调用 Git Bash 的 GNU 工具（split / wc / grep / sed / cat）执行，wget 使用 GNU Wget 1.25.0。

依赖：`nbformat`、`nbclient`、`ipykernel`。

```bash
# 注册内核（若尚未注册）
python -m ipykernel install --user --name hw04 --display-name "Python (hw04)"

# 全新内核重跑 Notebook
python run_hw05.py
```

## 完成情况

1. `wget` 下载 `moby.txt`（22655 行），`split` 默认切分为每文件 1000 行，另用 `part-` 前缀切分；`wc -l` 自检 total 与原文件行数一致。
2. `grep` 找出 6 行含 Mountains 的内容并显示保存；`sed` 替换为 Hills 后再次显示，确认替换生效。
3. 编写 `file_row_processing.sh`，按 `rows.txt` 的 5 个行号取行，结果文件共 6 行，断言全部通过。
4. Notebook 已在 conda `hw04` 环境全新内核下运行，12 个代码单元零报错。
5. 实验报告 9 页、2295 字，Word 可正常打开并导出 PDF。
