# OpenFIRE FIRECon 配置分析报告

## 概述

从官方配置文件中成功提取了 **AliensArmageddon.xml** 的OpenFIRE FIRECon配置信息，共发现 **12个OpenFIRE条目**。

## 关键发现

### 🔍 设备路径信息
**P1设备路径**:
```
\\?\HID#VID_F143&PID_0001&MI_02&Col02#7&b1d383b&0&0001#{378de44c-56ef-11d1-bc8c-00a0c91405dd}
```

**P2设备路径**:
```
\\?\HID#VID_F143&PID_0002&MI_02&Col02#7&a116b29&0&0001#{378de44c-56ef-11d1-bc8c-00a0c91405dd}
```

### 🎮 按钮映射配置

| 按钮名称 | 输入映射 | 鼠标按钮 | OpenFIRE绑定 |
|---------|---------|---------|-------------|
| Coin | Coin1 | LeftButton | OpenFIRE FIRECon P1 LeftButton |
| P1 Start | P1ButtonStart | LeftButton | OpenFIRE FIRECon P1 LeftButton |
| P1 Trigger | P1Button1 | LeftButton | OpenFIRE FIRECon P1 LeftButton |
| P1 Grenades | P1Button3 | MiddleButton | OpenFIRE FIRECon P1 MiddleButton |
| P1 Reload | P1Button2 | RightButton | OpenFIRE FIRECon P1 RightButton |
| P1 Light Gun | P1LightGun | None | OpenFIRE FIRECon P1 |
| P2 Start | P2ButtonStart | LeftButton | OpenFIRE FIRECon P2 LeftButton |
| P2 Trigger | P2Button1 | LeftButton | OpenFIRE FIRECon P2 LeftButton |
| P2 Grenades | P2Button3 | MiddleButton | OpenFIRE FIRECon P2 MiddleButton |
| P2 Reload | P2Button2 | RightButton | OpenFIRE FIRECon P2 RightButton |
| P2 Light Gun | P2LightGun | None | OpenFIRE FIRECon P2 |

### 📋 配置特点

1. **设备类型**: 所有OpenFIRE设备都配置为 `Mouse` 类型
2. **HID标识**: 
   - P1: `VID_F143&PID_0001`
   - P2: `VID_F143&PID_0002`
3. **鼠标按钮映射**:
   - LeftButton → 主要动作 (扳机、开始)
   - MiddleButton → 辅助动作 (手榴弹)
   - RightButton → 次要动作 (重装)
4. **光枪特殊配置**: P1/P2 Light Gun 按钮没有鼠标按钮映射，直接使用设备本身

### 🔧 隐藏设置分析

所有OpenFIRE配置的隐藏设置都为 `false`，表示：
- 在所有输入API模式下可见 (DirectInput, XInput, RawInput)
- 支持键盘和轴输入
- 不使用相对轴
- 不使用DPad模拟摇杆
- 不使用模拟轴瞄准

## 🎯 对模板更新的启示

### 1. 占位符设计
基于提取的信息，建议模板中的占位符结构：
```xml
<DevicePath>###LIGHTGUN1###</DevicePath>  <!-- 替换为实际HID路径 -->
<BindName>###LIGHTGUN1 NAME###</BindName>  <!-- 替换为设备名称 -->
<BindNameRi>###LIGHTGUN1 LeftButton###</BindNameRi>  <!-- 按钮特定绑定 -->
```

### 2. 设备路径映射
Integrum Assistant需要处理的HID变量：
```
GUNP1_HID = \\?\HID#VID_F143&PID_0001&MI_02&Col02#7&b1d383b&0&0001#{378de44c-56ef-11d1-bc8c-00a0c91405dd}
GUNP2_HID = \\?\HID#VID_F143&PID_0002&MI_02&Col02#7&a116b29&0&0001#{378de44c-56ef-11d1-bc8c-00a0c91405dd}
```

### 3. 按钮绑定模式
- **LeftButton**: 主要动作按钮
- **MiddleButton**: 辅助/特殊动作按钮  
- **RightButton**: 次要动作按钮
- **None**: 光枪本体 (无鼠标按钮映射)

## 📁 相关文件

- **提取脚本**: `extract_openfire_config.py`
- **配置数据**: `openfire_config_info.json`
- **源文件**: `Emulatorss/Teknoparrot/UserProfiles/AliensArmageddon.xml`

## 🔄 下一步建议

1. **更新IntegrumRetro.ini**: 确保包含正确的OpenFIRE设备HID映射
2. **验证占位符**: 确保模板中的占位符能正确映射到这些设备路径
3. **测试配置**: 使用实际OpenFIRE设备测试生成的配置文件
4. **扩展支持**: 考虑为其他光枪设备添加类似的配置支持

---
*分析时间: 2025年2月11日*
*基于: AliensArmageddon.xml 官方配置*
