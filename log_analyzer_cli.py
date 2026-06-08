#!/usr/bin/env python3
"""
命令行日志分析工具
用法示例:
    python log_analyzer_cli.py test.log
    python log_analyzer_cli.py test.log --format json
    python log_analyzer_cli.py test.log --level ERROR --show-errors
    python log_analyzer_cli.py test.log --format json --level WARNING
"""

import argparse
import json
import sys
from log_parser import LogAnalyzer  # 复用已有的分析器类


def main():
    parser = argparse.ArgumentParser(
        description="日志分析工具 - 统计 INFO/WARNING/ERROR 出现次数，支持过滤和多种输出格式"
    )
    parser.add_argument("log_file", help="要分析的日志文件路径")
    parser.add_argument(
        "--format", choices=["text", "json"], default="text",
        help="输出格式，默认为 text"
    )
    parser.add_argument(
        "--level", choices=["INFO", "WARNING", "ERROR"],
        help="只显示指定级别的统计（不指定则显示全部三个级别）"
    )
    parser.add_argument(
        "--show-errors", action="store_true",
        help="显示所有 ERROR 行的完整内容（仅当 --format text 时有效）"
    )
    args = parser.parse_args()

    # 1. 创建分析器并解析
    analyzer = LogAnalyzer(args.log_file)
    stats = analyzer.parse()

    # 2. 处理解析失败（文件不存在或为空）
    if stats is None:
        print(f"错误: 无法分析文件 '{args.log_file}'（文件不存在或为空）", file=sys.stderr)
        sys.exit(1)

    # 3. 根据输出格式处理
    if args.format == "json":
        output_json(args, analyzer, stats)
    else:
        output_text(args, analyzer, stats)


def output_text(args, analyzer, stats):
    """文本格式输出"""
    # 根据 --level 决定要显示的级别
    levels_to_show = ["INFO", "WARNING", "ERROR"]
    if args.level:
        levels_to_show = [args.level]

    print(f"日志分析报告: {args.log_file}")
    print("-" * 40)
    for level in levels_to_show:
        count = getattr(stats, level.lower())  # stats.info, stats.warning, stats.error
        print(f"{level}: {count}")

    # 如果要求显示错误行，并且没有用 --level 过滤掉 ERROR
    if args.show_errors:
        errors = analyzer.get_errors()
        if errors:
            print("\n错误详情 (ERROR 行):")
            for idx, err_line in enumerate(errors, 1):
                print(f"{idx:3d}. {err_line}")
        else:
            print("\n没有发现 ERROR 日志")


def output_json(args, analyzer, stats):
    """JSON 格式输出"""
    # 准备基础数据
    result = {
        "file": args.log_file,
        "stats": {
            "INFO": stats.info,
            "WARNING": stats.warning,
            "ERROR": stats.error
        }
    }

    # 如果指定了 --level，只保留该级别（可选：也可以保留全部，由调用方过滤）
    if args.level:
        level_lower = args.level.lower()
        result["stats"] = {args.level: getattr(stats, level_lower)}

    # 如果要求显示错误行，加入 errors 字段
    if args.show_errors:
        result["errors"] = analyzer.get_errors()

    # 输出 JSON
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()