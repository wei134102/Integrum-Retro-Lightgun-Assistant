#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提取模板文件中的占位符位置信息，然后覆盖到官方配置文件中
生成既包含最新配置又保留占位符的新示例文件
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import json
import re

def extract_placeholders_from_template(template_path):
    """从模板文件中提取占位符信息"""
    try:
        tree = ET.parse(template_path)
        root = tree.getroot()
        
        placeholders = {}
        
        # 递归遍历所有元素，查找占位符
        def find_placeholders(element, path=""):
            current_path = f"{path}/{element.tag}" if path else element.tag
            
            # 检查文本内容中的占位符
            if element.text and isinstance(element.text, str):
                text_placeholders = re.findall(r'###([^#]+)###', element.text)
                for placeholder in text_placeholders:
                    placeholders[placeholder] = {
                        'path': current_path,
                        'original_text': element.text,
                        'type': 'text'
                    }
            
            # 检查属性中的占位符
            for attr_name, attr_value in element.attrib.items():
                if isinstance(attr_value, str):
                    attr_placeholders = re.findall(r'###([^#]+)###', attr_value)
                    for placeholder in attr_placeholders:
                        placeholders[placeholder] = {
                            'path': f"{current_path}@{attr_name}",
                            'original_text': attr_value,
                            'type': 'attribute'
                        }
            
            # 递归处理子元素
            for child in element:
                find_placeholders(child, current_path)
        
        find_placeholders(root)
        return placeholders
        
    except Exception as e:
        print(f"提取占位符时出错 {template_path}: {e}")
        return {}

def merge_official_with_placeholders(official_path, placeholders, output_path):
    """将占位符合并到官方配置文件中"""
    try:
        # 解析官方文件
        official_tree = ET.parse(official_path)
        official_root = official_tree.getroot()
        
        # 应用占位符到官方文件
        for placeholder, info in placeholders.items():
            path_parts = info['path'].split('@')
            element_path = path_parts[0]
            attr_name = path_parts[1] if len(path_parts) > 1 else None
            
            # 查找目标元素
            target_element = find_element_by_path(official_root, element_path)
            
            if target_element is not None:
                if info['type'] == 'text' and target_element.text is not None:
                    # 如果官方文件的这个位置是占位符，或者我们想要保持占位符
                    original_placeholder = info['original_text']
                    target_element.text = original_placeholder
                    
                elif info['type'] == 'attribute' and attr_name:
                    # 处理属性占位符
                    target_element.set(attr_name, info['original_text'])
        
        # 保存合并后的文件
        official_tree.write(output_path, encoding='utf-8', xml_declaration=True)
        return True
        
    except Exception as e:
        print(f"合并文件时出错 {official_path}: {e}")
        return False

def find_element_by_path(root, path):
    """根据路径查找XML元素"""
    parts = path.strip('/').split('/')
    current = root
    
    for part in parts:
        if part:  # 跳过空字符串
            # 查找匹配的子元素
            found = False
            for child in current:
                if child.tag == part:
                    current = child
                    found = True
                    break
            if not found:
                return None
    
    return current

def process_all_games():
    """处理所有游戏文件"""
    base_dir = Path(__file__).parent
    template_dir = base_dir / "Integrum Retro" / "Templates" / "Teknoparrot"
    official_dir = base_dir / "Emulatorss" / "Teknoparrot" / "UserProfiles"
    output_dir = base_dir / "Integrum Retro" / "Templates" / "Teknoparrot_Updated"
    
    # 创建输出目录
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 存储所有占位符信息
    all_placeholders = {}
    
    print("🔍 提取模板文件中的占位符...")
    
    # 获取所有模板文件
    template_files = list(template_dir.glob("*.xml"))
    
    for template_file in template_files:
        game_name = template_file.stem
        print(f"📝 处理 {game_name}.xml...")
        
        # 提取占位符
        placeholders = extract_placeholders_from_template(template_file)
        all_placeholders[game_name] = placeholders
        
        if placeholders:
            print(f"  发现 {len(placeholders)} 个占位符")
            for ph in list(placeholders.keys())[:5]:  # 显示前5个
                print(f"    - {ph}")
            if len(placeholders) > 5:
                print(f"    - ... 还有 {len(placeholders) - 5} 个")
        
        # 查找对应的官方文件
        official_file = official_dir / f"{game_name}.xml"
        output_file = output_dir / f"{game_name}.xml"
        
        if official_file.exists():
            # 合并占位符到官方文件
            success = merge_official_with_placeholders(official_file, placeholders, output_file)
            if success:
                print(f"  ✅ 已生成更新的示例文件")
            else:
                print(f"  ❌ 生成失败")
        else:
            print(f"  ⚠️  官方文件不存在，复制模板文件")
            import shutil
            shutil.copy2(template_file, output_file)
    
    # 保存占位符信息到JSON文件
    placeholders_json = output_dir / "placeholders_info.json"
    with open(placeholders_json, 'w', encoding='utf-8') as f:
        json.dump(all_placeholders, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 占位符信息已保存到: {placeholders_json}")
    print(f"📁 更新的示例文件已保存到: {output_dir}")
    
    # 生成统计报告
    total_placeholders = sum(len(phs) for phs in all_placeholders.values())
    print(f"\n📊 统计信息:")
    print(f"  处理文件数: {len(template_files)}")
    print(f"  总占位符数: {total_placeholders}")
    
    # 统计最常见的占位符
    placeholder_counts = {}
    for placeholders in all_placeholders.values():
        for ph in placeholders:
            placeholder_counts[ph] = placeholder_counts.get(ph, 0) + 1
    
    print(f"\n🔢 最常见的占位符:")
    for ph, count in sorted(placeholder_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {ph}: {count} 个文件")

def main():
    print("=== 占位符提取和合并工具 ===\n")
    print("这个工具将:")
    print("1. 从模板文件中提取占位符位置信息")
    print("2. 将占位符应用到官方最新配置文件")
    print("3. 生成既包含最新配置又保留占位符的新示例文件\n")
    
    process_all_games()
    
    print("\n🎉 处理完成！")
    print("\n📋 使用说明:")
    print("1. 新的示例文件位于: Integrum Retro/Templates/Teknoparrot_Updated/")
    print("2. 占位符信息保存在: placeholders_info.json")
    print("3. 可以用这些新文件替换原来的模板文件")

if __name__ == "__main__":
    main()
