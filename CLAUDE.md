# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个基于FastAPI的JM漫画下载器API服务。它使用`jmcomic`库来下载漫画内容，并将图片转换为PDF格式。

## 项目结构

- `main.py`: FastAPI应用主文件，包含下载接口
- `pyproject.toml`: 项目依赖配置文件
- `Dockerfile`: Docker容器配置文件
- `result/`: 下载结果存储目录
  - `down/`: 原始图片下载目录
  - `pdf/`: 转换后的PDF文件目录

## 核心功能

1. 提供REST API接口 `/api/hi` 接收下载请求
2. 使用jmcomic库下载指定ID的漫画
3. 自动将下载的图片转换为PDF格式
4. 支持通过API直接下载生成的PDF文件

## 开发命令

### 安装依赖
```bash
uv sync
```

### 运行服务
```bash
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

### 构建Docker镜像
```bash
docker build -t jm-downloader .
```

### 运行Docker容器
```bash
docker run -p 8000:8000 jm-downloader
```

## 代码架构

### 主要组件
- `main.py` 中的FastAPI应用是核心服务
- 使用 `jmcomic` 库处理漫画下载逻辑
- PDF生成功能通过 `img2pdf` 插件实现

### API接口
- POST `/api/hi` - 触发漫画下载
- GET `/api/files/{filename}` - 下载生成的PDF文件

### 配置说明
- `dir_rule.base_dir` 指定图片下载基础目录
- `plugins.after_photo` 配置了img2pdf插件用于生成PDF