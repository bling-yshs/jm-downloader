import logging
import os
from pathlib import Path
from typing import Optional

import jmcomic
import yaml
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="JM Downloader API")


class DownloadRequest(BaseModel):
    id: str


OPTION_FILE = Path("option.yml")


def load_option():
    if not OPTION_FILE.is_file():
        raise FileNotFoundError(f"option file not found: {OPTION_FILE.resolve()}")
    return jmcomic.create_option_by_file(str(OPTION_FILE))


def read_base_dir_from_option() -> Path:
    try:
        with OPTION_FILE.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        base_dir = (
                data.get("dir_rule", {}).get("base_dir")
                or data.get("download", {}).get("dir_rule", {}).get("base_dir")
        )
        if not base_dir:
            return Path.cwd()
        return Path(base_dir).resolve()
    except Exception:
        return Path.cwd()


def find_download_dir(base_dir: Path, search_id: str) -> Optional[Path]:
    try:
        candidates = []
        for root, dirs, _files in os.walk(base_dir):
            for d in dirs:
                if search_id in d:
                    p = Path(root) / d
                    try:
                        mtime = p.stat().st_mtime
                    except OSError:
                        mtime = 0
                    candidates.append((mtime, p))
        if candidates:
            candidates.sort(reverse=True)
            return candidates[0][1]
    except Exception:
        pass
    return None


def read_pdf_config_from_option() -> tuple[Path, str]:
    try:
        with OPTION_FILE.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        plugins = (data.get("plugins") or {})
        after_photo = plugins.get("after_photo") or []
        for item in after_photo:
            if isinstance(item, dict) and item.get("plugin") == "img2pdf":
                kwargs = item.get("kwargs") or {}
                pdf_dir = kwargs.get("pdf_dir") or "result/pdf/"
                filename_rule = kwargs.get("filename_rule") or "Pid"
                return Path(pdf_dir), filename_rule
    except Exception:
        pass
    return Path("result/pdf/"), "Pid"


def build_pdf_relative_path(photo_id: str) -> str:
    pdf_dir, filename_rule = read_pdf_config_from_option()
    base_name = photo_id
    # 简单支持常见规则：Pid（章节ID）
    if filename_rule and filename_rule.lower() not in ("pid",):
        base_name = photo_id
    pdf_path = (pdf_dir / f"{base_name}.pdf")
    # 以项目根为相对路径输出
    try:
        rel = pdf_path.resolve().relative_to(Path.cwd())
        return rel.as_posix()
    except Exception:
        return pdf_path.as_posix().lstrip("./")


def build_pdf_absolute_path(photo_id: str) -> Path:
    pdf_dir, filename_rule = read_pdf_config_from_option()
    base_name = photo_id
    if filename_rule and filename_rule.lower() not in ("pid",):
        base_name = photo_id
    return (pdf_dir / f"{base_name}.pdf").resolve()


def _load_base_option_dict() -> dict:
    data: dict = {}
    try:
        with OPTION_FILE.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except Exception:
        data = {}
    return data


def create_option_with_password(photo_id: str):
    base = _load_base_option_dict()
    plugins = base.setdefault("plugins", {})
    after_photo = plugins.setdefault("after_photo", [])

    # 找到/创建 img2pdf 插件项
    img2pdf_item = None
    for item in after_photo:
        if isinstance(item, dict) and item.get("plugin") == "img2pdf":
            img2pdf_item = item
            break
    if img2pdf_item is None:
        img2pdf_item = {"plugin": "img2pdf", "kwargs": {}}
        after_photo.append(img2pdf_item)

    kwargs = img2pdf_item.setdefault("kwargs", {})
    enc = kwargs.setdefault("encrypt", {})
    enc["password"] = str(photo_id)

    # 生成 YAML 文本并构造 option
    text = yaml.safe_dump(base, allow_unicode=True, sort_keys=False)
    return jmcomic.create_option_by_str(text)


# 静态文件挂载：对外暴露 PDF 目录，供外部直接下载
_pdf_dir, _ = read_pdf_config_from_option()
try:
    _resolved_pdf_dir = _pdf_dir.resolve()
    _resolved_pdf_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/api/files", StaticFiles(directory=str(_resolved_pdf_dir), html=False), name="api-files")
except Exception:
    # 若挂载失败，不影响接口调用；但外部无法直接下载文件
    pass


@app.post("/api/hi")
def trigger_download(request: DownloadRequest):
    raw_id = request.id.strip()
    numeric_id = raw_id[1:] if raw_id.lower().startswith('p') else raw_id
    # 如果目标PDF已存在，直接返回
    try:
        existing_pdf = build_pdf_absolute_path(numeric_id)
        if existing_pdf.is_file():
            return {"success": True, "data": existing_pdf.name, "msg": ""}
    except Exception:
        pass
    try:
        option = create_option_with_password(numeric_id)
        jmcomic.download_photo(numeric_id, option)
    except Exception as exc:
        logging.exception("Download failed for %s", request.id)
        return {"success": False, "data": None, "msg": str(exc)}
    # 下载后再次确认PDF存在
    try:
        pdf_abs_path = build_pdf_absolute_path(numeric_id)
        if pdf_abs_path.is_file():
            return {"success": True, "data": pdf_abs_path.name, "msg": ""}
        return {"success": False, "data": None, "msg": f"pdf not found: {pdf_abs_path.as_posix()}"}
    except Exception as exc:
        return {"success": False, "data": None, "msg": str(exc)}
