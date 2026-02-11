#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
正确合并占位符到官方配置文件
保持占位符结构，同时获取最新的配置内容
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import json
import re
import shutil

def extract_placeholders_from_template(template_path):
    """从模板文件中提取占位符信息"""
    try:
        tree = ET.parse(template_path)
        root = tree.getroot()
        
        placeholders = {}
        
        # 递归遍历所有元素，记录占位符位置
        def find_and_record_placeholders(element, parent_path=""):
            current_path = f"{parent_path}/{element.tag}" if parent_path else element.tag
            
            # 检查文本内容中的占位符
            if element.text and isinstance(element.text, str):
                text_placeholders = re.findall(r'###([^#]+)###', element.text)
                for placeholder in text_placeholders:
                    placeholders[placeholder] = {
                        'path': current_path,
                        'original_text': element.text,
                        'type': 'text',
                        'element': element  # 保存元素引用
                    }
            
            # 检查属性中的占位符
            for attr_name, attr_value in element.attrib.items():
                if isinstance(attr_value, str):
                    attr_placeholders = re.findall(r'###([^#]+)###', attr_value)
                    for placeholder in attr_placeholders:
                        placeholders[placeholder] = {
                            'path': f"{current_path}@{attr_name}",
                            'original_text': attr_value,
                            'type': 'attribute',
                            'element': element,
                            'attr_name': attr_name
                        }
            
            # 递归处理子元素
            for child in element:
                find_and_record_placeholders(child, current_path)
        
        find_and_record_placeholders(root)
        return placeholders
        
    except Exception as e:
        print(f"提取占位符时出错 {template_path}: {e}")
        return {}

def create_merged_file(official_path, placeholders, output_path):
    """创建合并后的文件：以官方文件为基础，但在占位符位置保持占位符"""
    try:
        # 解析官方文件
        official_tree = ET.parse(official_path)
        official_root = official_tree.getroot()
        
        # 应用占位符到官方文件
        for placeholder, info in placeholders.items():
            element = info['element']
            
            if info['type'] == 'text':
                # 直接设置元素的文本为占位符文本
                element.text = info['original_text']
                
            elif info['type'] == 'attribute':
                # 设置属性为占位符文本
                element.set(info['attr_name'], info['original_text'])
        
        # 保存合并后的文件
        # 确保XML声明正确
        ET.register_namespace('', '')
        official_tree.write(output_path, encoding='utf-8', xml_declaration=True)
        return True
        
    except Exception as e:
        print(f"合并文件时出错 {official_path}: {e}")
        return False

def process_all_games():
    """处理所有游戏文件"""
    base_dir = Path(__file__).parent
    template_dir = base_dir / "Integrum Retro" / "Templates" / "Teknoparrot"
    official_dir = base_dir / "Emulatorss" / "Teknoparrot" / "UserProfiles"
    output_dir = base_dir / "Integrum Retro" / "Templates" / "Teknoparrot_Merged"
    
    # 创建输出目录
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 存储所有占位符信息
    all_placeholders = {}
    processed_count = 0
    success_count = 0
    
    print("🔍 开始处理模板文件...")
    
    # 获取所有模板文件
    template_files = list(template_dir.glob("*.xml"))
    
    for template_file in template_files:
        game_name = template_file.stem
        processed_count += 1
        
        print(f"📝 处理 {game_name}.xml...")
        
        # 提取占位符
        placeholders = extract_placeholders_from_template(template_file)
        all_placeholders[game_name] = placeholders
        
        if placeholders:
            print(f"  发现 {len(placeholders)} 个占位符")
        
        # 查找对应的官方文件
        official_file = official_dir / f"{game_name}.xml"
        output_file = output_dir / f"{game_name}.xml"
        
        if official_file.exists():
            # 创建合并文件
            success = create_merged_file(official_file, placeholders, output_file)
            if success:
                success_count += 1
                print(f"  ✅ 已生成合并文件")
            else:
                print(f"  ❌ 生成失败")
        else:
            print(f"  ⚠️  官方文件不存在，复制模板文件")
            shutil.copy2(template_file, output_file)
    
    # 保存占位符信息到JSON文件（不包含Element对象）
    placeholders_for_json = {}
    for game_name, placeholders in all_placeholders.items():
        placeholders_for_json[game_name] = {}
        for ph_name, ph_info in placeholders.items():
            placeholders_for_json[game_name][ph_name] = {
                'path': ph_info['path'],
                'original_text': ph_info['original_text'],
                'type': ph_info['type']
            }
    
    placeholders_json = output_dir / "placeholders_mapping.json"
    with open(placeholders_json, 'w', encoding='utf-8') as f:
        json.dump(placeholders_for_json, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 占位符映射信息已保存到: {placeholders_json}")
    print(f"📁 合并的示例文件已保存到: {output_dir}")
    
    # 生成统计报告
    total_placeholders = sum(len(phs) for phs in all_placeholders.values())
    print(f"\n📊 处理结果:")
    print(f"  处理文件数: {processed_count}")
    print(f"  成功合并数: {success_count}")
    print(f"  总占位符数: {total_placeholders}")
    
    return output_dir

def verify_merged_file(template_file, merged_file):
    """验证合并文件是否正确保留了占位符"""
    try:
        # 检查模板中的占位符
        template_tree = ET.parse(template_file)
        template_text = ET.tostring(template_tree.getroot(), encoding='unicode')
        template_placeholders = set(re.findall(r'###([^#]+)###', template_text))
        
        # 检查合并文件中的占位符
        merged_tree = ET.parse(merged_file)
        merged_text = ET.tostring(merged_tree.getroot(), encoding='unicode')
        merged_placeholders = set(re.findall(r'###([^#]+)###', merged_text))
        
        # 比较占位符
        missing = template_placeholders - merged_placeholders
        extra = merged_placeholders - template_placeholders
        
        return {
            'template_count': len(template_placeholders),
            'merged_count': len(merged_placeholders),
            'missing': list(missing),
            'extra': list(extra),
            'match': len(missing) == 0 and len(extra) == 0
        }
        
    except Exception as e:
        return {'error': str(e)}

def main():
    print("=== 占位符合并工具 ===\n")
    print("这个工具将:")
    print("1. 以官方最新配置文件为基础")
    print("2. 在占位符位置恢复占位符")
    print("3. 保持其他所有最新配置内容")
    print("4. 生成既新又保持模板结构的示例文件\n")
    
    output_dir = process_all_games()
    
    # 验证几个文件
    print(f"\n🔍 验证合并结果...")
    test_files = ['2Spicy.xml', 'HOTD4.xml', 'AliensExtermination.xml']
    
    for test_file in test_files:
        template_path = Path(__file__).parent / "Integrum Retro" / "Templates" / "Teknoparrot" / test_file
        merged_path = output_dir / test_file
        
        if template_path.exists() and merged_path.exists():
            result = verify_merged_file(template_path, merged_path)
            if result.get('match', False):
                print(f"  ✅ {test_file}: 占位符匹配正确")
            else:
                print(f"  ⚠️  {test_file}: 占位符不匹配")
                if 'missing' in result:
                    print(f"    缺失: {result['missing']}")
                if 'extra' in result:
                    print(f"    多余: {result['extra']}")
    
    print(f"\n🎉 处理完成！")
    print(f"\n📋 下一步操作:")
    print(f"1. 检查生成的文件: {output_dir}")
    print(f"2. 验证占位符是否正确保留")
    print(f"3. 如果满意，可以用这些文件替换原模板文件")

if __name__ == "__main__":
    main()
