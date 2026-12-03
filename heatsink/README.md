# xcn55n-heatsink

面向 Xilinx Alveo U55N 加速卡（Varium C1100，器件 XCU55N）的散热板。`C1100` 是卡型号，不是铜材。

## 当前状态

- 已下单：无背面 CNC 齿的 6061-T6 铝板，数量 1，平台智能打样已通过。
- 铝板 STEP 不包含铜片；铜片使用 2.0 mm 铜板按 DXF 外轮廓单独切割。
- 独立 fin 块/齿未下单，工程图不作为交付物。

## 文件

```text
README.md                              # 项目与铝板说明
COPPER.md                              # 铜片外发切割说明
heatsink.py                            # CadQuery 主模型与交付文件导出
requirements.txt
release/
├── U55N_heatsink_plate_no_fins.step   # 完整无齿铝板，不含铜片
└── U55N_copper_boss_2mm.dxf           # 铜片 1:1 闭合切割轮廓
scripts/
├── common.py                          # 输出路径
├── thermal_common.py                  # 风扇-鳍片-热阻求解器
├── thermal_fin_opt.py
├── thermal_pwm.py
└── thermal_stock.py
```

铜片尺寸、圆角和加工要求见 [COPPER.md](COPPER.md)。DXF 只包含切割轮廓，不含中心线、尺寸线或文字。

## 铝板参数

- 材料：6061-T6；数量：1
- 整体 Z = 10.0 mm（背面 -1.7 至螺柱顶 8.3）
- 非热管槽区板厚 3.7 mm（3.5 + 0.2 背面垫层）；槽区基体 3.5 mm
- 热管槽 41.7 × 80 mm；背面深 2.6 mm（槽底 0.9）；正面方槽深 0.9 mm（底 1.1）
- 元件薄垫块 E5/E8：高 0.2 mm，12.4 × 25.6 mm
- 螺纹孔深度均含 0.5 mm 余量：
  - A 耳片 2×M2.5，底孔 φ2.05，深 4.5 mm
  - A 套筒 2×M2.5，底孔 φ2.05，深 6.5 mm
  - B 中间 4×M2，底孔 φ1.6，深 6.5 mm
  - C 左侧端面 2×M2.5，底孔 φ2.05，深 7.5 mm
- B 螺柱顶 Ø3.0 受 PCB 孔 3.2～3.3 mm 限制；M2 侧壁约 0.7 mm，攻丝时用切削丝锥并注意薄壁。

平台仿真中 E5/E8 与相邻 3.0 凸台黏连（1.0 mm 间隙 + 1 mm 刀），按现状接受。

## 重新生成

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

# 生成 release/ 中的铝板 STEP 和铜片切割 DXF
python heatsink.py --no-fins

# 带齿模型仅作本地调试，输出到 out/reference/
python heatsink.py

# 热分析输出到 stdout
python scripts/thermal_fin_opt.py
python scripts/thermal_pwm.py
python scripts/thermal_stock.py
```

热分析采用 60 × 84 mm 鳍片堆假设，不代表本次无齿铝板；后续需按实际 fin 块几何重算。
