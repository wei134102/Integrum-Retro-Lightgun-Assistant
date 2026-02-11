#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
根据官方配置文件更新模板文件的关键部分
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import shutil
import json

def load_comparison_report():
    """加载对比报告"""
    report_path = Path(__file__).parent / "config_comparison_report.json"
    if report_path.exists():
        with open(report_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def update_template_file(template_path, official_path, differences):
    """更新模板文件"""
    try:
        # 解析模板文件
        template_tree = ET.parse(template_path)
        template_root = template_tree.getroot()
        
        # 解析官方文件
        official_tree = ET.parse(official_path)
        official_root = official_tree.getroot()
        
        updated_fields = []
        
        for diff in differences:
            if diff['type'] == 'basic_field':
                field_name = diff['field']
                official_value = diff['official']
                
                # 更新基本字段
                existing_elem = template_root.find(field_name)
                if existing_elem is not None:
                    old_value = existing_elem.text or ''
                    existing_elem.text = official_value
                    updated_fields.append(f"{field_name}: '{old_value}' → '{official_value}'")
                else:
                    # 如果字段不存在，创建它
                    new_elem = ET.SubElement(template_root, field_name)
                    new_elem.text = official_value
                    updated_fields.append(f"{field_name}: [新增] '{official_value}'")
                    
            elif diff['type'] == 'config_value':
                field_name = diff['field']
                official_value = diff['official']
                official_hint = diff.get('official_hint', '')
                
                # 查找配置字段
                config_elem = template_root.find('ConfigValues')
                if config_elem is None:
                    config_elem = ET.SubElement(template_root, 'ConfigValues')
                
                # 查找对应的FieldInformation
                field_found = False
                for field_info in config_elem.findall('FieldInformation'):
                    name_elem = field_info.find('FieldName')
                    if name_elem is not None and name_elem.text == field_name:
                        value_elem = field_info.find('FieldValue')
                        if value_elem is not None:
                            old_value = value_elem.text or ''
                            value_elem.text = official_value
                            updated_fields.append(f"配置 {field_name}: '{old_value}' → '{official_value}'")
                            
                            # 更新提示
                            hint_elem = field_info.find('Hint')
                            if hint_elem is not None and official_hint:
                                hint_elem.text = official_hint
                                updated_fields.append(f"提示 {field_name}: 更新提示")
                        
                        field_found = True
                        break
                
                # 如果字段不存在，创建新的FieldInformation
                if not field_found:
                    new_field_info = ET.SubElement(config_elem, 'FieldInformation')
                    
                    name_elem = ET.SubElement(new_field_info, 'FieldName')
                    name_elem.text = field_name
                    
                    value_elem = ET.SubElement(new_field_info, 'FieldValue')
                    value_elem.text = official_value
                    
                    type_elem = ET.SubElement(new_field_info, 'FieldType')
                    type_elem.text = 'Text'  # 默认类型
                    
                    if official_hint:
                        hint_elem = ET.SubElement(new_field_info, 'Hint')
                        hint_elem.text = official_hint
                    
                    updated_fields.append(f"配置 {field_name}: [新增] '{official_value}'")
        
        # 保存更新后的模板
        template_tree.write(template_path, encoding='utf-8', xml_declaration=True)
        
        return updated_fields
        
    except Exception as e:
        print(f"更新 {template_path} 时出错: {e}")
        return []

def main():
    base_dir = Path(__file__).parent
    template_dir = base_dir / "Integrum Retro" / "Templates" / "Teknoparrot"
    official_dir = base_dir / "Emulatorss" / "Teknoparrot" / "UserProfiles"
    
    # 备份模板目录
    backup_dir = base_dir / "Integrum Retro" / "Templates" / "Teknoparrot_backup"
    if backup_dir.exists():
        shutil.rmtree(backup_dir)
    shutil.copytree(template_dir, backup_dir)
    print(f"📁 模板已备份到: {backup_dir}")
    
    # 加载对比报告
    report = load_comparison_report()
    
    if not report:
        print("❌ 找不到对比报告，请先运行 compare_configs.py")
        return
    
    print("🔄 开始更新模板文件...\n")
    
    total_updates = 0
    
    for game_file, differences in report.items():
        template_path = template_dir / game_file
        official_path = official_dir / game_file
        
        if not template_path.exists():
            print(f"⚠️  模板文件不存在: {template_path}")
            continue
            
        if not official_path.exists():
            print(f"⚠️  官方文件不存在: {official_path}")
            continue
        
        print(f"📝 更新 {game_file}...")
        
        # 更新模板
        updated_fields = update_template_file(template_path, official_path, differences)
        
        if updated_fields:
            print(f"  ✅ 更新了 {len(updated_fields)} 个字段:")
            for field in updated_fields[:5]:  # 只显示前5个
                print(f"    - {field}")
            if len(updated_fields) > 5:
                print(f"    - ... 还有 {len(updated_fields) - 5} 个字段")
            total_updates += len(updated_fields)
        else:
            print(f"  ℹ️  无需更新")
    
    print(f"\n🎉 更新完成！总共更新了 {total_updates} 个字段")
    print(f"📁 原模板已备份到: {backup_dir}")
    
    # 生成更新摘要
    summary = {
        'total_files_updated': len(report),
        'total_fields_updated': total_updates,
        'backup_location': str(backup_dir),
        'timestamp': str(Path(__file__).stat().st_mtime)
    }
    
    summary_path = base_dir / "template_update_summary.json"
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"📄 更新摘要已保存到: {summary_path}")

if __name__ == "__main__":
    main()
