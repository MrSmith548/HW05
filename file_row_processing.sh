#!/usr/bin/env bash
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
        printf '第 %s 行: %s\n' "$n" "$line" | tee -a "$output_file"
        count=$((count + 1))
    fi
done < "$rows_file"

printf '共处理 %s 行\n' "$count" | tee -a "$output_file"
