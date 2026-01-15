#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
输出目录管理工具
用于创建规范化的输出目录结构，并保存各阶段的产物
"""

from pathlib import Path
from datetime import datetime
import re
import json


def create_output_dir(project_name: str, base_dir: str = "outputs") -> Path:
    """
    创建带时间戳的输出目录
    
    Args:
        project_name: 项目名称
        base_dir: 基础输出目录，默认为 "outputs"
    
    Returns:
        创建的输出目录路径
    """
    # 生成时间戳
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 清理项目名称
    clean_name = sanitize_filename(project_name)
    
    # 创建目录名
    dir_name = f"{timestamp}_{clean_name}"
    output_path = Path(base_dir) / dir_name
    
    # 创建目录结构
    output_path.mkdir(parents=True, exist_ok=True)
    (output_path / "images").mkdir(exist_ok=True)
    
    print(f"✅ 创建输出目录: {output_path}")
    return output_path


def save_phase_output(phase: str, content: str, output_dir: Path, ext: str = "md") -> Path:
    """
    保存某个阶段的输出文件
    
    Args:
        phase: 阶段标识 (如 "01_draft", "02_deai", "03_final")
        content: 文件内容
        output_dir: 输出目录路径
        ext: 文件扩展名，默认 "md"
    
    Returns:
        保存的文件路径
    """
    file_path = output_dir / f"{phase}.{ext}"
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    
    print(f"✅ 保存 {phase}: {file_path.name}")
    return file_path


def extract_project_name(content: str, fallback: str = "未命名项目") -> str:
    """
    从文案内容中提取项目名称
    
    提取规则：
    1. 优先从【标题】标记中提取
    2. 取标题前6个字符
    3. 如果没有标题，使用 fallback
    
    Args:
        content: 文案内容
        fallback: 默认名称
    
    Returns:
        项目名称
    """
    # 尝试匹配【标题】：xxx 的格式
    title_pattern = r"【标题】[：:]\s*(.+)"
    match = re.search(title_pattern, content)
    
    if match:
        title = match.group(1).strip()
        # 取前6个字符
        return title[:6] if len(title) > 6 else title
    
    return fallback


def sanitize_filename(name: str) -> str:
    """
    清理文件名，移除非法字符
    
    Args:
        name: 原始文件名
    
    Returns:
        清理后的文件名
    """
    # Windows 文件名非法字符
    illegal_chars = r'[<>:"/\\|?*]'
    
    # 替换为下划线
    clean_name = re.sub(illegal_chars, "_", name)
    
    # 移除首尾空格
    clean_name = clean_name.strip()
    
    # 如果为空，使用默认名称
    if not clean_name:
        clean_name = "untitled"
    
    return clean_name


def save_image_metadata(image_info: list, output_dir: Path) -> Path:
    """
    保存图片元数据信息
    
    Args:
        image_info: 图片信息列表，每项包含 {type, position_hint, prompt, path}
        output_dir: 输出目录
    
    Returns:
        元数据文件路径
    """
    metadata_path = output_dir / "images_metadata.json"
    
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(image_info, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 保存图片元数据: {metadata_path.name}")
    return metadata_path


if __name__ == "__main__":
    # 测试代码
    test_content = """
    【标题】：模仿与创新的辩证法
    【摘要】：探讨模仿与创新的关系
    """
    
    # 提取项目名称
    project_name = extract_project_name(test_content)
    print(f"提取的项目名称: {project_name}")
    
    # 创建输出目录
    output_dir = create_output_dir(project_name)
    
    # 保存测试文件
    save_phase_output("01_draft", test_content, output_dir)
    
    print("\n测试完成！")
