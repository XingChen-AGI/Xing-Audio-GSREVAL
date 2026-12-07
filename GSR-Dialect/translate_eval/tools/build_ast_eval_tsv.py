#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_ast_eval_tsv.py —— 生成 AST 一致性评测所需的 4 列 TSV
================================================================
供 tools/eval_score_ds.py 使用: 按 key 连接三份文件, 输出
    id \t source_dialect \t reference_mandarin \t machine_translation

  --source-file     jsonl, 每行含 key(样本 id) 与 query(方言原文)
  --reference-file  参考普通话译文, 每行 id<空白>text (优先 tab, 兼容空格)
  --mt-file         待评机器翻译, 每行 id<空白>text (优先 tab, 兼容空格)
  --output-file     输出 4 列 TSV

样本集与顺序由 --source-file 驱动 (与 eval_dialect_consistency.py 三文件模式一致);
字段内的 \t / 换行会替换为空格, 避免串列。
"""
import argparse
import json


def load_id_text(path):
    """读取 'id<空白>text' 文件, 返回 {id: text} (优先按 tab 切分, 否则按任意空白切分一次)。"""
    values = {}
    with open(path, encoding="utf-8") as f:
        for ln in f:
            ln = ln.rstrip("\r\n")
            if not ln.strip():
                continue
            parts = ln.split("\t", 1) if "\t" in ln else ln.split(None, 1)
            if len(parts) != 2 or not parts[0].strip():
                continue
            values[parts[0].strip()] = parts[1].strip()
    return values


def clean(s):
    """把字段内的制表符/换行替换为空格, 保证一行一条、4 列不串。"""
    return str(s or "").replace("\t", " ").replace("\r", " ").replace("\n", " ")


def main():
    ap = argparse.ArgumentParser(description="生成 AST 一致性评测 4 列 TSV")
    ap.add_argument("--source-file", required=True, help="jsonl, 含 key 与 query(方言原文)")
    ap.add_argument("--reference-file", required=True, help="参考普通话译文, id<空白>text")
    ap.add_argument("--mt-file", required=True, help="待评机器翻译, id<空白>text")
    ap.add_argument("--output-file", required=True, help="输出 4 列 TSV")
    args = ap.parse_args()

    refs = load_id_text(args.reference_file)
    mts = load_id_text(args.mt_file)

    n = 0
    with open(args.source_file, encoding="utf-8") as fi, \
            open(args.output_file, "w", encoding="utf-8") as fo:
        for ln in fi:
            ln = ln.strip()
            if not ln:
                continue
            obj = json.loads(ln)
            key = str(obj.get("key", "")).strip()
            if not key:
                continue
            src = clean(obj.get("query", ""))
            ref = clean(refs.get(key, ""))
            mt = clean(mts.get(key, ""))
            fo.write(f"{clean(key)}\t{src}\t{ref}\t{mt}\n")
            n += 1

    print(f"[build_ast_eval_tsv] {args.source_file} -> {args.output_file}  rows={n}")


if __name__ == "__main__":
    main()