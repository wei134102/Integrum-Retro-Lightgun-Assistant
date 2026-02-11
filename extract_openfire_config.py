#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从官方配置文件中提取OpenFIRE FIRECon相关的配置信息到JSON文件
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import json
import re

def extract_openfire_info(xml_file):
    """从XML文件中提取OpenFIRE FIRECon相关信息"""
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        openfire_info = {
            'file_name': xml_file.name,
            'game_name': root.findtext('GameName', ''),
            'game_path': root.findtext('GamePath', ''),
            'openfire_entries': []
        }
        
        # 查找所有JoystickButtons元素
        for joystick_element in root.findall('.//JoystickButtons'):
            # 检查这个JoystickButtons是否包含OpenFIRE FIRECon
            has_openfire = False
            
            # 检查所有子元素的文本内容
            for child in joystick_element.iter():
                if child.text and 'OpenFIRE FIRECon' in child.text:
                    has_openfire = True
                    break
            
            # 检查属性
            for attr_value in joystick_element.attrib.values():
                if isinstance(attr_value, str) and 'OpenFIRE FIRECon' in attr_value:
                    has_openfire = True
                    break
            
            if has_openfire:
                entry = extract_joystick_button_info(joystick_element)
                if entry:
                    openfire_info['openfire_entries'].append(entry)
        
        return openfire_info
        
    except Exception as e:
        print(f"处理文件 {xml_file} 时出错: {e}")
        return None

def extract_joystick_button_info(joystick_element):
    """从JoystickButtons元素中提取详细信息"""
    if joystick_element.tag != 'JoystickButtons':
        return None
    
    entry = {}
    
    # 提取基本信息
    button_name = joystick_element.findtext('ButtonName', '')
    input_mapping = joystick_element.findtext('InputMapping', '')
    hint = joystick_element.findtext('Hint', '')
    
    entry['button_name'] = button_name
    entry['input_mapping'] = input_mapping
    entry['hint'] = hint
    
    # 提取RawInputButton信息
    raw_input = joystick_element.find('RawInputButton')
    if raw_input is not None:
        device_path = raw_input.findtext('DevicePath', '')
        device_type = raw_input.findtext('DeviceType', '')
        mouse_button = raw_input.findtext('MouseButton', '')
        keyboard_key = raw_input.findtext('KeyboardKey', '')
        
        entry['device_path'] = device_path
        entry['device_type'] = device_type
        entry['mouse_button'] = mouse_button
        entry['keyboard_key'] = keyboard_key
    
    # 提取绑定名称
    bind_name_ri = joystick_element.findtext('BindNameRi', '')
    bind_name = joystick_element.findtext('BindName', '')
    
    entry['bind_name_ri'] = bind_name_ri
    entry['bind_name'] = bind_name
    
    # 提取隐藏设置
    hide_settings = {}
    for child in joystick_element:
        if child.tag.startswith('Hide'):
            hide_settings[child.tag] = child.text or 'false'
    
    entry['hide_settings'] = hide_settings
    
    return entry

def process_all_files():
    """处理所有官方配置文件"""
    base_dir = Path(__file__).parent
    official_dir = base_dir / "Emulatorss" / "Teknoparrot" / "UserProfiles"
    
    all_openfire_info = []
    
    print("🔍 扫描官方配置文件中的OpenFIRE FIRECon信息...")
    
    # 获取所有XML文件
    xml_files = list(official_dir.glob("*.xml"))
    
    for xml_file in xml_files:
        print(f"📝 检查 {xml_file.name}...")
        
        openfire_info = extract_openfire_info(xml_file)
        if openfire_info and openfire_info['openfire_entries']:
            all_openfire_info.append(openfire_info)
            print(f"  ✅ 发现 {len(openfire_info['openfire_entries'])} 个OpenFIRE条目")
            
            # 显示详细信息
            for i, entry in enumerate(openfire_info['openfire_entries'], 1):
                print(f"    {i}. {entry.get('button_name', '')} -> {entry.get('device_path', '')}")
        else:
            print(f"  ⚪ 无OpenFIRE信息")
    
    # 保存到JSON文件
    output_file = base_dir / "openfire_config_info.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_openfire_info, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 OpenFIRE配置信息已保存到: {output_file}")
    
    # 生成统计报告
    total_entries = sum(len(info['openfire_entries']) for info in all_openfire_info)
    games_with_openfire = len(all_openfire_info)
    
    print(f"\n📊 统计信息:")
    print(f"  包含OpenFIRE的游戏数: {games_with_openfire}")
    print(f"  总OpenFIRE条目数: {total_entries}")
    
    # 显示游戏列表
    if all_openfire_info:
        print(f"\n🎮 包含OpenFIRE的游戏:")
        for info in all_openfire_info:
            game_name = info.get('game_name', info['file_name'])
            entry_count = len(info['openfire_entries'])
            print(f"  - {game_name}: {entry_count} 个条目")
    
    return output_file

def main():
    print("=== OpenFIRE FIRECon 配置提取工具 ===\n")
    print("这个工具将:")
    print("1. 扫描所有官方配置文件")
    print("2. 提取包含'OpenFIRE FIRECon'的配置信息")
    print("3. 保存到JSON文件供参考\n")
    
    output_file = process_all_files()
    
    print(f"\n🎉 提取完成！")
    print(f"\n📋 生成的文件:")
    print(f"  - {output_file}")
    print(f"\n📝 用途:")
    print(f"  - 了解OpenFIRE设备的配置结构")
    print(f"  - 作为更新模板的参考")
    print(f"  - 分析设备路径和绑定关系")

if __name__ == "__main__":
    main()
