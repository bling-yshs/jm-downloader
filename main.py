import logging
import shutil
import subprocess
from pathlib import Path

import jmcomic
import yaml
from litestar import Litestar, post
from litestar.static_files import StaticFilesConfig
from pydantic import BaseModel

from exception_handlers import global_exception_handler
from schemas import R


class DownloadReq(BaseModel):
    id: str


# 统一的配置字典
CONFIG_DICT = {
    "plugins": {
        "after_init": [
            {"plugin": "find_update"}
        ],
        "after_photo": [
            {
                "plugin": "img2pdf",
                "kwargs": {
                    "pdf_dir": "./result/pdf/",
                    "filename_rule": "Pid"
                }
            }
        ]
    },
    "dir_rule": {
        "base_dir": "./result/down/",
        "rule": "Bd_Pid"
    }
}


def read_pdf_config_from_option() -> tuple[Path, str]:
    # 直接返回硬编码的pdf配置
    return Path("./result/pdf/"), "Pid"

def build_pdf_absolute_path(photo_id: str) -> Path:
    pdf_dir, filename_rule = read_pdf_config_from_option()
    base_name = photo_id
    if filename_rule and filename_rule.lower() not in ("pid",):
        base_name = photo_id
    return (pdf_dir / f"{base_name}.pdf").resolve()


def create_option(photo_id: str):
    # 使用统一的配置字典，不包含加密部分
    # 生成 YAML 文本并构造 option
    text = yaml.safe_dump(CONFIG_DICT, allow_unicode=True, sort_keys=False)
    return jmcomic.create_option_by_str(text)


# 获取PDF目录用于静态文件配置
_pdf_dir, _ = read_pdf_config_from_option()
_resolved_pdf_dir = _pdf_dir.resolve()
_resolved_pdf_dir.mkdir(parents=True, exist_ok=True)


@post("/api/hi")
def trigger_download(data: DownloadReq) -> R:
    raw_id = data.id.strip()
    numeric_id = raw_id[1:] if raw_id.lower().startswith('p') else raw_id
    # 如果目标PDF已存在，直接返回
    existing_pdf = build_pdf_absolute_path(numeric_id)
    if existing_pdf.is_file():
        return R.success({"filename": existing_pdf.name})

    option = create_option(numeric_id)
    jmcomic.download_photo(numeric_id, option)

    # 下载后确认PDF存在
    pdf_abs_path = build_pdf_absolute_path(numeric_id)
    if pdf_abs_path.is_file():
        # 使用GhostScript压缩PDF并加密
        try:
            # 创建临时文件路径
            tmp_path = pdf_abs_path.with_suffix('.tmp')
            subprocess.run([
                "gs",
                "-q",
                "-dNOPAUSE",
                "-dBATCH",
                "-sDEVICE=pdfwrite",
                f"-sUserPassword={numeric_id}",
                f"-sOwnerPassword={numeric_id}",
                "-dPDFSETTINGS=/screen",
                "-dSAFER",
                "-o",
                str(tmp_path),
                str(pdf_abs_path)
            ], check=True, capture_output=True)
            logging.info("com ok")
            # 用加密后的文件替换原文件
            tmp_path.replace(pdf_abs_path)
        except subprocess.CalledProcessError as e:
            logging.error(f"GhostScript compression failed: {e}")
        except FileNotFoundError:
            logging.error("GhostScript not found, skipping compression")
        return R.success({"filename": pdf_abs_path.name})
    return R.failure("404", f"pdf not found: {pdf_abs_path.as_posix()}")


def clear_directory(dir_path: Path):
    if not dir_path.is_dir():
        return
    for item in dir_path.iterdir():
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()


@post("/api/deleteById")
def delete_by_id(data: DownloadReq) -> R:
    raw_id = data.id.strip()
    numeric_id = raw_id[1:] if raw_id.lower().startswith('p') else raw_id

    # 删除PDF文件
    pdf_path = build_pdf_absolute_path(numeric_id)
    pdf_deleted = False
    if pdf_path.is_file():
        pdf_path.unlink()
        pdf_deleted = True

    # 删除下载目录
    down_dir = Path(f"./result/down/{numeric_id}")
    dir_deleted = False
    if down_dir.is_dir():
        shutil.rmtree(down_dir)
        dir_deleted = True

    return R.success({
        "id": numeric_id,
        "pdf_deleted": pdf_deleted,
        "dir_deleted": dir_deleted
    })


# 创建Litestar应用
app = Litestar(
    route_handlers=[trigger_download, delete_by_id],
    static_files_config=[
        StaticFilesConfig(directories=[_resolved_pdf_dir], path="/api/files", html_mode=False)
    ],
    exception_handlers={
        Exception: global_exception_handler
    }
)
