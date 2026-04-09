#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""回复话术知识库 CLI 入口。

小红书、抖音等平台共用。使用方式：
  cd store-onboarding && uv run python scripts/reply_kb_cli.py <command> [options]

输出: JSON（ensure_ascii=False）
"""

from __future__ import annotations

import argparse
import json
import os
import sys

# 确保 scripts 目录在 path 中
_SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)

# Windows 控制台默认编码不支持中文，强制 UTF-8
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def _output(data: dict, exit_code: int = 0) -> None:
    """输出 JSON 并退出。"""
    print(json.dumps(data, ensure_ascii=False, indent=2))
    sys.exit(exit_code)


def cmd_kb_add(args: argparse.Namespace) -> None:
    from kb.storage import add_entry
    from kb.vector import add_to_vector_store

    keywords = [k.strip() for k in (args.keywords or "").split(",") if k.strip()]
    result = add_entry(
        entry_type=args.type,
        content=args.content,
        question=args.question,
        answer=args.answer,
        template_type=args.template_type,
        keywords=keywords if keywords else None,
        category=args.category,
    )
    if result.get("status") == "ok":
        try:
            add_to_vector_store(result["entry"])
        except Exception:
            pass
    _output(result)


def cmd_kb_search(args: argparse.Namespace) -> None:
    from kb.search import search

    result = search(
        query=args.query,
        mode=args.mode,
        limit=args.limit,
        entry_type=args.type,
        template_type=args.template_type,
    )
    _output(result)


def cmd_kb_search_vector(args: argparse.Namespace) -> None:
    from kb.vector import search_vector

    result = search_vector(
        query=args.query,
        top_k=args.top_k,
        entry_type=args.type,
        template_type=args.template_type,
    )
    _output(result)


def cmd_kb_list(args: argparse.Namespace) -> None:
    from kb.storage import list_entries

    entries = list_entries()
    _output({"results": entries, "count": len(entries)})


def cmd_kb_delete(args: argparse.Namespace) -> None:
    from kb.storage import delete_entry
    from kb.vector import remove_from_vector_store

    result = delete_entry(args.id)
    if result.get("status") == "ok":
        remove_from_vector_store(args.id)
    _output(result)


def cmd_kb_rebuild_index(args: argparse.Namespace) -> None:
    from kb.vector import rebuild_index

    result = rebuild_index(
        entry_type=args.type,
        template_type=args.template_type,
    )
    _output(result)


def main() -> None:
    parser = argparse.ArgumentParser(description="回复话术知识库 CLI（小红书/抖音通用）")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # kb-add
    sub = subparsers.add_parser("kb-add", help="添加知识库条目")
    sub.add_argument("--type", required=True, help="reply|qa|template")
    sub.add_argument("--content", help="回复话术（reply/template 必填）")
    sub.add_argument("--question", help="问题（qa 必填）")
    sub.add_argument("--answer", help="答案（qa 必填）")
    sub.add_argument("--template-type", help="模板类型（template 必填，如 感谢/咨询）")
    sub.add_argument("--keywords", help="关键词（逗号分隔）")
    sub.add_argument("--category", help="分类")
    sub.set_defaults(func=cmd_kb_add)

    # kb-search
    sub = subparsers.add_parser("kb-search", help="关键词检索知识库")
    sub.add_argument("--query", required=True, help="检索关键词")
    sub.add_argument("--mode", default="fuzzy", help="exact|fuzzy")
    sub.add_argument("--limit", type=int, default=10, help="最多返回条数")
    sub.add_argument("--type", help="过滤 type: reply|qa|template")
    sub.add_argument("--template-type", help="过滤 template_type")
    sub.set_defaults(func=cmd_kb_search)

    # kb-search-vector
    sub = subparsers.add_parser("kb-search-vector", help="向量相似度检索知识库")
    sub.add_argument("--query", required=True, help="检索 query")
    sub.add_argument("--top-k", type=int, default=5, help="返回 top-k 条")
    sub.add_argument("--type", help="过滤 type: reply|qa|template")
    sub.add_argument("--template-type", help="过滤 template_type")
    sub.set_defaults(func=cmd_kb_search_vector)

    # kb-list
    sub = subparsers.add_parser("kb-list", help="列出所有知识库条目")
    sub.set_defaults(func=cmd_kb_list)

    # kb-delete
    sub = subparsers.add_parser("kb-delete", help="按 id 删除条目")
    sub.add_argument("--id", required=True, help="条目 ID")
    sub.set_defaults(func=cmd_kb_delete)

    # kb-rebuild-index
    sub = subparsers.add_parser("kb-rebuild-index", help="重建向量索引")
    sub.add_argument("--type", help="仅重建指定 type")
    sub.add_argument("--template-type", help="仅重建指定 template_type")
    sub.set_defaults(func=cmd_kb_rebuild_index)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
