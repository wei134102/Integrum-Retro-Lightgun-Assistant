#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对比官方配置文件和模板文件的差异，找出需要更新的关键部分
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import json

def parse_xml_file(xml_path):
    """解析XML文件并返回元素树"""
    try:
        tree = ET.parse(xml_path)
        return tree.getroot()
    except Exception as e:
        print(f"无法解析 {xml_path}: {e}")
        return None

def extract_key_fields(root):
    """提取关键字段"""
    if root is None:
        return {}
    
    result = {}
    
    # 基本信息
    result['GamePath'] = root.findtext('GamePath', '')
    result['TestMenuParameter'] = root.findtext('TestMenuParameter', '')
    result['EmulationProfile'] = root.findtext('EmulationProfile', '')
    result['GameProfileRevision'] = root.findtext('GameProfileRevision', '')
    result['EmulatorType'] = root.findtext('EmulatorType', '')
    result['ExecutableName'] = root.findtext('ExecutableName', '')
    result['InvertedMouseAxis'] = root.findtext('InvertedMouseAxis', '')
    result['GunGame'] = root.findtext('GunGame', '')
    
    # 光枪坐标范围
    result['xAxisMin'] = root.findtext('xAxisMin', '')
    result['xAxisMax'] = root.findtext('xAxisMax', '')
    result['yAxisMin'] = root.findtext('yAxisMin', '')
    result['yAxisMax'] = root.findtext('yAxisMax', '')
    
    # 配置值
    config_values = {}
    config_elem = root.find('ConfigValues')
    if config_elem is not None:
        for field_info in config_elem.findall('FieldInformation'):
            field_name = field_info.findtext('FieldName', '')
            field_value = field_info.findtext('FieldValue', '')
            hint = field_info.findtext('Hint', '')
            if field_name:
                config_values[field_name] = {
                    'value': field_value,
                    'hint': hint
                }
    
    result['ConfigValues'] = config_values
    
    # 输入映射 - 查找光枪相关的
    input_mappings = []
    for joystick in root.findall('.//JoystickButtons'):
        button_name = joystick.findtext('ButtonName', '')
        input_mapping = joystick.findtext('InputMapping', '')
        device_path = joystick.findtext('.//DevicePath', '')
        
        if 'Gun' in button_name or 'GUN' in input_mapping or 'LIGHTGUN' in device_path:
            input_mappings.append({
                'button_name': button_name,
                'input_mapping': input_mapping,
                'device_path': device_path
            })
    
    result['GunInputMappings'] = input_mappings
    
    return result

def compare_configs(official_data, template_data):
    """对比两个配置，返回差异"""
    differences = []
    
    # 检查基本字段
    basic_fields = ['GamePath', 'EmulationProfile', 'GameProfileRevision', 
                   'EmulatorType', 'ExecutableName', 'InvertedMouseAxis', 'GunGame',
                   'xAxisMin', 'xAxisMax', 'yAxisMin', 'yAxisMax']
    
    for field in basic_fields:
        official_val = official_data.get(field, '')
        template_val = template_data.get(field, '')
        if official_val != template_val:
            differences.append({
                'type': 'basic_field',
                'field': field,
                'official': official_val,
                'template': template_val
            })
    
    # 检查配置值
    official_config = official_data.get('ConfigValues', {})
    template_config = template_data.get('ConfigValues', {})
    
    all_config_keys = set(official_config.keys()) | set(template_config.keys())
    
    for key in all_config_keys:
        official_val = official_config.get(key, {}).get('value', '')
        template_val = template_config.get(key, {}).get('value', '')
        if official_val != template_val:
            differences.append({
                'type': 'config_value',
                'field': key,
                'official': official_val,
                'template': template_val,
                'official_hint': official_config.get(key, {}).get('hint', ''),
                'template_hint': template_config.get(key, {}).get('hint', '')
            })
    
    # 检查光枪输入映射
    official_guns = official_data.get('GunInputMappings', [])
    template_guns = template_data.get('GunInputMappings', [])
    
    # 简单对比数量和关键映射
    if len(official_guns) != len(template_guns):
        differences.append({
            'type': 'gun_mapping_count',
            'official_count': len(official_guns),
            'template_count': len(template_guns)
        })
    
    return differences

def main():
    # 设置路径
    base_dir = Path(__file__).parent
    official_dir = base_dir / "Emulatorss" / "Teknoparrot" / "UserProfiles"
    template_dir = base_dir / "Integrum Retro" / "Templates" / "Teknoparrot"
    
    # 要对比的光枪游戏列表
    gun_games = [
        "2Spicy.xml", "HOTD4.xml", "HOTDSD.xml", "AliensExtermination.xml",
        "JurassicPark.xml", "LostLand.xml", "Rambo.xml", "Terminator.xml",
        "Transformers.xml", "WalkingDead.xml", "WartranTroopers.xml"
    ]
    
    all_differences = {}
    
    print("=== 开始对比官方配置和模板文件 ===\n")
    
    for game_file in gun_games:
        official_path = official_dir / game_file
        template_path = template_dir / game_file
        
        if not official_path.exists():
            print(f"⚠️  官方文件不存在: {official_path}")
            continue
            
        if not template_path.exists():
            print(f"⚠️  模板文件不存在: {template_path}")
            continue
        
        print(f"🔍 对比 {game_file}...")
        
        # 解析文件
        official_root = parse_xml_file(official_path)
        template_root = parse_xml_file(template_path)
        
        if official_root is None or template_root is None:
            print(f"❌ 无法解析 {game_file}")
            continue
        
        # 提取数据
        official_data = extract_key_fields(official_root)
        template_data = extract_key_fields(template_root)
        
        # 对比
        differences = compare_configs(official_data, template_data)
        
        if differences:
            all_differences[game_file] = differences
            print(f"  📝 发现 {len(differences)} 个差异")
        else:
            print(f"  ✅ 无差异")
    
    # 生成报告
    print("\n=== 差异汇总 ===")
    
    # 统计最常见的差异类型
    field_changes = {}
    config_changes = {}
    
    for game_file, diffs in all_differences.items():
        print(f"\n📄 {game_file}:")
        
        for diff in diffs:
            if diff['type'] == 'basic_field':
                field_name = diff['field']
                field_changes[field_name] = field_changes.get(field_name, 0) + 1
                print(f"  🔧 {field_name}: '{diff['template']}' → '{diff['official']}'")
                
            elif diff['type'] == 'config_value':
                field_name = diff['field']
                config_changes[field_name] = config_changes.get(field_name, 0) + 1
                print(f"  ⚙️  {field_name}: '{diff['template']}' → '{diff['official']}'")
                if diff['official_hint'] != diff['template_hint']:
                    print(f"      提示: '{diff['template_hint']}' → '{diff['official_hint']}'")
                    
            elif diff['type'] == 'gun_mapping_count':
                print(f"  🎯 光枪映射数量: {diff['template_count']} → {diff['official_count']}")
    
    print(f"\n=== 最常见的字段变化 ===")
    print("基础字段:")
    for field, count in sorted(field_changes.items(), key=lambda x: x[1], reverse=True):
        print(f"  {field}: {count} 个文件")
    
    print("\n配置值:")
    for field, count in sorted(config_changes.items(), key=lambda x: x[1], reverse=True):
        print(f"  {field}: {count} 个文件")
    
    # 保存详细报告
    report_path = base_dir / "config_comparison_report.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(all_differences, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 详细报告已保存到: {report_path}")

if __name__ == "__main__":
    main()
