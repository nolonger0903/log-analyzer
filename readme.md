# Log Analyzer CLI

一个用 Python 编写的命令行日志分析工具，用于统计日志文件中 INFO、WARNING、ERROR 级别的出现次数，支持多种输出格式和过滤功能。

## 功能特点

- 统计 INFO、WARNING、ERROR 各级别日志数量
- 支持文本和 JSON 两种输出格式
- 可按级别过滤显示结果
- 可显示所有 ERROR 行的详细内容
- 缓存设计，避免重复 I/O 操作

## 项目结构

```
log-analyzer/
├── log_parser.py        # 日志分析核心类
├── log_analyzer_cli.py  # 命令行入口文件
└── .env                 # 环境变量配置（可选）
```

## 使用方法

```bash
# 基础用法
python log_analyzer_cli.py test.log

# 输出 JSON 格式
python log_analyzer_cli.py test.log --format json

# 只统计 ERROR 级别
python log_analyzer_cli.py test.log --level ERROR

# 显示错误详情
python log_analyzer_cli.py test.log --level ERROR --show-errors
```

## 环境要求

- Python 3.7+
- 依赖库：python-dotenv

## 安装与运行

```bash
# 1. 克隆项目
git clone https://github.com/nolonger0903/log-analyzer.git

# 2. 进入项目目录
cd log-analyzer

# 3. 安装依赖
pip install python-dotenv

# 4. 运行
python log_analyzer_cli.py test.log
```

## 技术栈

- Python 标准库（argparse、json、logging）
- dataclasses
- python-dotenv

## 许可证

MIT