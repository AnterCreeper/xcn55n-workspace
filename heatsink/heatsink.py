import sys

import cadquery as cq

from scripts.common import OUT_DIR, RELEASE_DIR, ensure_dirs

NO_FINS = "--no-fins" in sys.argv  # 报价版: 不减材出背面CNC齿, 只出平板

S = 5.0  # blend数值 -> mm (blend值/2=cm, *10=mm)

# ===== 可调参数 =====
PLATE_T = 2.0            # 底板正面(卡侧)表面 z (原始位置, 不动)
BACK_T = 1.5             # 背面向下加厚 mm (总板厚=PLATE_T+BACK_T=3.5, 加厚全在背面; 热管槽深=0.9+BACK_T... 见下)
BACK_PAD = 0.2           # 无齿报价版: 背面非槽区加厚, 整体 Z=8.3-(-1.7)=10.0 (平台标准料厚)
WEB_RELIEF_R = 1.5       # 清 0.2 残层的四角圆角半径 mm (可配置)
R_EAR = 2.0              # 耳片(Cube.006/007)外角圆角半径 mm
R_INNER = 1.5            # 槽/窗内凹角圆角半径 mm (CNC走刀需要, ~刀具半径, 默认适配D3mm刀)
BOSS_TOP = 3.2           # 凸台顶面 z (板面+0.7, 相对芯片的接口, 锁定不动)
BOSS_T = 2.1             # 铜片总厚 mm -> 底面z=1.1=管顶(焊接零间隙); 凸台边缘探入定位窝0.2被窝沿卡住X/Y, 窝内悬空不碰板(热隔离)
POCKET_DEPTH = 0.9       # 中央凹槽(Cube.002)深度 mm, 从板面向下
POCKET005_DEPTH = 2.0    # 底边槽(Cube.005)深度 mm, 盲槽不穿透, 从板面向下 (实测)
BOSS_EDGE_R = 0.5       # 凸台四角竖直边圆角 mm (2D轮廓圆角, 三轴可做)
SCREW_D = 2.05           # 6xM2.5 攻丝底孔 (A 4 + C 2; M2.5x0.45)
SLEEVE_D = 0.96 * S      # 螺丝套筒外径 4.8mm
TOP_Z = 6.5              # 套筒/耳片顶面高度 (与Cube.006顶面齐平)
STUD_D1 = 3.8            # 核心螺柱第一层外径 mm
STUD_D2 = 3.0            # 核心螺柱第二层外径 mm (受PCB孔3.2-3.3限制; M2侧壁0.7)
STUD_T2_H = 1.8          # 第二层突出高度 mm (相对第一层顶面)
STUD_HOLE_D = 1.6        # 4xM2 攻丝底孔 (B, 螺柱顶面; M2x0.4)
STUD_HOLE_DEPTH = 6.5    # 螺柱盲孔深度 mm, 从柱顶(8.3)向下 -> 孔底z=1.8, 不穿底
STUD_TOP = TOP_Z + STUD_T2_H  # 柱顶 z = 8.3
PIPE_W = 8.4             # 扁平热管宽度 mm
PIPE_T = 2.5             # 扁平热管厚度 mm (槽深2.6, 管基本嵌入板内, 仅0.1活动间隙)
PIPE_CLR = 0.3           # 热管与散热件不接触间隙 mm
PIPE_L = 80.0            # 热管长度 mm
GROOVE_N = 4             # 热管数量 (沿X并排, 槽合并为一条通槽, 管间不留料; 4管cap~200W)
GROOVE_PITCH = 11.0      # 管中心距 mm (4x8.4mm@11 -> 总宽41.7, 两端留1.8mm于凸台45宽内)

def box(cx, cy, sx, sy, z0, z1):
    return cq.Workplane("XY").box(sx, sy, z1 - z0, centered=(True, True, False)).translate((cx, cy, z0))

def rbox(cx, cy, sx, sy, z0, z1, r):
    return (cq.Workplane("XY")
            .sketch().rect(sx, sy).vertices().fillet(r).finalize()
            .extrude(z1 - z0).translate((cx, cy, z0)))

def cyl(cx, cy, d, z0, z1):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((cx, cy, z0))

# ===== 底板: 直角矩形 165 x 92.5 (外轮廓不圆角), z -BACK_T ~ PLATE_T =====
base = cq.Workplane("XY").box(33 * S, 18.5 * S, PLATE_T + BACK_T, centered=(True, True, False)).translate((0, 0, -BACK_T))

# ===== 合并: 套筒x2 + 耳片006/007(圆角)/008 =====
base = base.union(cyl(15.7 * S, 8.743 * S, SLEEVE_D, PLATE_T, TOP_Z))    # 套筒 上
base = base.union(cyl(15.7 * S, -8.457 * S, SLEEVE_D, PLATE_T, TOP_Z))   # 套筒 下
base = base.union(rbox(-15.82 * S, 50.1, 2.16 * S, 8.7, -BACK_T, TOP_Z, R_EAR))   # Cube.006 耳片 (原数据y错位0.4mm有缝, 已修正为伸入板身0.5mm; 与板背齐平)
base = base.union(rbox(-15.82 * S, -8.17 * S, 2.16 * S, 2.16 * S, -BACK_T, TOP_Z, R_EAR))   # Cube.007
base = base.union(box(-15.45 * S, 50.1, 2.1 * S, 8.7, -BACK_T, PLATE_T))          # Cube.008 (同样伸入板身, 消除相切缝)

# ===== 挖除 (cutter带圆角 -> 槽内角自带R, 满足CNC走刀) =====
base = base.cut(rbox(15 * S, -4.45 * S, 5 * S, 4.8 * S, -S, PLATE_T + 2 * S, R_INNER))     # 001 右缘槽, 穿透
base = base.cut(rbox(1.75 * S, 1.5 * S, 11.5 * S, 11.5 * S, PLATE_T - POCKET_DEPTH, PLATE_T + 2 * S, R_INNER))  # 002 中央凹槽, 盲槽
base = base.cut(rbox(-11 * S - 1, -0.75 * S, 11.4 * S + 2, 9 * S, -S, PLATE_T + 2 * S, R_INNER))  # 003 左侧大窗, 穿透, cutter左伸1mm消除相切
base = base.cut(rbox(-4.8 * S, -8.6 * S - 1.25, 1.7 * S, 1.3 * S + 2.5, -S, PLATE_T + 2 * S, R_INNER))   # 004 底边方孔, 穿透, cutter加长使圆角完全移出板缘
base = base.cut(rbox(-11.2 * S, -8.75 * S - 1.25, 6.5 * S, 1 * S + 2.5, PLATE_T - POCKET005_DEPTH, PLATE_T + 2 * S, R_INNER))  # 005 底边槽, 盲槽, cutter加长使圆角完全移出板缘

# ===== 热管通槽: 3管合并一条, 宽=(N-1)*pitch+管宽+间隙=32.3, 长80 =====
# X以凸台中心(8.75)为中心, Y以板中心(0)为中心 -> y -40~40, 两端盲端R1.5; 先于凸台切割, 凸台完整盖在槽上(铜片盖住热管)
# 深度只到凹槽底面(z=1.1): 背面开口走管, 正面仅在中央凹槽范围内透空, 凹槽外正面封闭
_gw = (GROOVE_N - 1) * GROOVE_PITCH + PIPE_W + PIPE_CLR
# 无齿报价版: 槽深按新背面(-1.7)量仍为 2.6, 槽底抬到 0.9, 与正面方槽(底1.1)之间留 0.2 材料(不打穿)
GROOVE_BOTTOM = PLATE_T - POCKET_DEPTH - (BACK_PAD if NO_FINS else 0.0)
base = base.cut(rbox(1.75 * S, 0, _gw, PIPE_L, -S, GROOVE_BOTTOM, R_INNER))

# ===== 最后加凸台009 (在通槽之后union, 凸台不被切) =====
# 凸台=独立铜片(总厚BOSS_T), 焊在热管上, 顶面接触芯片(z=BOSS_TOP锁定); 底面z=1.4悬空于坑内, 只与管顶接触
boss = rbox(1.75 * S, 1.5 * S, 9 * S, 7 * S, BOSS_TOP - BOSS_T, BOSS_TOP, BOSS_EDGE_R)  # 凸台四角2D圆角(竖直边), 三轴可做
base = base.union(boss)

# ===== 凸台定位窝: 凹槽002底面局部加深0.2mm (45.3x35.3滑配), 凸台X/Y落位防滑移; 凸台底仍悬空0.5不碰板(热隔离) =====
base = base.cut(rbox(1.75 * S, 1.5 * S, 45.3, 35.3, PLATE_T - POCKET_DEPTH - 0.2, PLATE_T - POCKET_DEPTH + 0.1, BOSS_EDGE_R))

# ===== 无齿报价版: 从背面把热管槽局部加深 0.2, 清掉凸台外的 0.2 残层 =====
# 宽度=热管槽宽 _gw; 长度=正面方槽 11.5*S + 2*R; 中心=底部凸台中心; 四角 R 可配置
if NO_FINS:
    base = base.cut(rbox(1.75 * S, 1.5 * S,
                         _gw, 11.5 * S + 2 * WEB_RELIEF_R,
                         GROOVE_BOTTOM, PLATE_T - POCKET_DEPTH,
                         WEB_RELIEF_R))

# ===== 元件接触凸台x12 (用户在KiCad按实物测量绘制, 中心坐标已确认): 从板面(z=PLATE_T)升起h, 四角R同主凸台 =====
# (cx, cy, sx, sy, h) mm; h=板面起算高度 -> 顶面z=PLATE_T+h
COMP_BOSSES = [
    (-73.90,  39.95,  5.2,  5.2, 2.8),
    (-57.00,  42.35,  7.8,  7.8, 3.0),
    (-50.60,  28.15,  7.8,  7.8, 3.0),
    (-53.90, -36.85,  5.2,  5.2, 2.8),
    ( 56.31,  31.75, 12.4, 25.6, 0.2),
    ( 67.41,  35.85,  7.8,  7.8, 3.0),
    ( 67.41,  22.05,  7.8,  7.8, 3.0),
    ( 58.51,   4.35, 12.4, 25.6, 0.2),
    ( 69.61,   8.25,  7.8,  7.8, 3.0),
    ( 69.61,  -5.35,  7.8,  7.8, 3.0),
    ( 46.71, -24.48,  5.2,  5.2, 2.8),
    ( 61.11, -39.85,  5.2,  5.2, 2.8),
]
for bx, by, bsx, bsy, bh in COMP_BOSSES:
    base = base.union(rbox(bx, by, bsx, bsy, PLATE_T, PLATE_T + bh, BOSS_EDGE_R))

# ===== 核心固定螺柱x4: 52(X) x 70(Y) 阵列, 以凸台中心(8.75, 7.5)为中心 =====
# 两层圆柱(实际为锥体, 简化): 第一层 ⌀3.8 板面->套筒顶(6.5), 第二层 ⌀3.0 再突出1.8 -> 8.3
STUD_XY = [(1.75 * S - 26, 1.5 * S - 35), (1.75 * S + 26, 1.5 * S - 35),
           (1.75 * S - 26, 1.5 * S + 35), (1.75 * S + 26, 1.5 * S + 35)]
for sx, sy in STUD_XY:
    base = base.union(cyl(sx, sy, STUD_D1, PLATE_T, TOP_Z))
    base = base.union(cyl(sx, sy, STUD_D2, TOP_Z, STUD_TOP))

# ===== 背面CNC鳍片: 75x90扣合鳍片区(以(8.75,0)为中心)之外的剩余区域 =====
# 鳍片沿X长条(1mm刀沿X铣槽), 节距3mm厚1mm, 长条两端半圆R0.5(刀尖自然成形), z 0向下FIN_H
# Z向每~FIN_SEG均匀断开(FIN_BREAK_W宽切口); 区域轮廓带圆角
FIN_H = 15.0             # 鳍片高度 mm (双槽预算34.8: 元件间隙~5 + 板2.5 + 鳍片15 + 风扇15 ≈ 38超限一点点, 装配时再抠)
FIN_PITCH = 3.0          # 鳍片节距(中心到中心) mm
FIN_T = 1.0              # 鳍片厚度 mm (间隙=节距-厚度=2mm)
FIN_SEG = 15.0           # 断开分段长度 mm (经验值15~25, 仿真影响仅几个百分点)
FIN_BREAK_W = 2.0        # 断开切口宽 mm (~刀径)
FIN_REGIONS = [          # (x0, x1, y0, y1) 直角矩形区域, MOS管位置两条, 四周留2mm不顶板边
    (46.25, 80.5, -8.0, 44.25),      # +X侧 MOS区 (右缘槽001以北)
    (-80.5, -28.75, 21.0, 44.25),    # 光模块侧 MOS区 (窗口003以北)
]
if not NO_FINS:
    fins = None
    for x0, x1, y0, y1 in FIN_REGIONS:
        region = box((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, -BACK_T - FIN_H, -BACK_T)
        reg_fins = None
        nf = int((y1 - y0 - FIN_T) // FIN_PITCH) + 1
        for i in range(nf):
            fy = y0 + FIN_T / 2 + i * FIN_PITCH
            f = rbox((x0 + x1) / 2, fy, x1 - x0, FIN_T, -BACK_T - FIN_H, -BACK_T, FIN_T / 2)
            reg_fins = f if reg_fins is None else reg_fins.union(f)
        reg_fins = reg_fins.intersect(region)
        L = x1 - x0
        ns = max(1, round((L + FIN_BREAK_W) / (FIN_SEG + FIN_BREAK_W)))
        seg = (L - (ns - 1) * FIN_BREAK_W) / ns
        for k in range(1, ns):
            xb = x0 + k * seg + (k - 0.5) * FIN_BREAK_W
            reg_fins = reg_fins.cut(box(xb, (y0 + y1) / 2, FIN_BREAK_W, y1 - y0 + 2, -BACK_T - FIN_H - 1, -BACK_T + 1))
        fins = reg_fins if fins is None else fins.union(reg_fins)
    base = base.union(fins)

# ===== 耳片根部内凹竖直边倒圆 (阶梯内角, CNC走刀必需; 只处理板厚范围内的真内凹边, 耳片自身R2切点边不动) =====
for ex, ey in [(-82.5, 45.75), (-82.5, -35.45), (-72.0, 46.25)]:
    sel = base.edges("|Z").filter(lambda e, x=ex, y=ey: abs(e.Center().x - x) < 0.6 and abs(e.Center().y - y) < 0.6 and 0 < e.Center().z < PLATE_T)
    base = sel.fillet(R_INNER)

# ===== 无齿报价版: 背面非槽区加 0.2 垫层, 整体 Z=10.0; 热管槽/通窗/通槽保持原开口 =====
if NO_FINS:
    pad = box(0, 0, 33 * S, 18.5 * S, -BACK_T - BACK_PAD, -BACK_T)
    for cutter in (
        rbox(15 * S, -4.45 * S, 5 * S, 4.8 * S, -BACK_T - BACK_PAD - 1, -BACK_T + 1e-3, R_INNER),
        rbox(-11 * S - 1, -0.75 * S, 11.4 * S + 2, 9 * S, -BACK_T - BACK_PAD - 1, -BACK_T + 1e-3, R_INNER),
        rbox(-4.8 * S, -8.6 * S - 1.25, 1.7 * S, 1.3 * S + 2.5, -BACK_T - BACK_PAD - 1, -BACK_T + 1e-3, R_INNER),
        rbox(1.75 * S, 0, _gw, PIPE_L, -BACK_T - BACK_PAD - 1, -BACK_T + 1e-3, R_INNER),
    ):
        pad = pad.cut(cutter)
    # 两个耳片 + 008 台阶也加厚 0.2, 外轮廓跟随耳片 R2
    pad = pad.union(rbox(-15.82 * S, 50.1, 2.16 * S, 8.7,
                         -BACK_T - BACK_PAD, -BACK_T, R_EAR))
    pad = pad.union(rbox(-15.82 * S, -8.17 * S, 2.16 * S, 2.16 * S,
                         -BACK_T - BACK_PAD, -BACK_T, R_EAR))
    pad = pad.union(box(-15.45 * S, 50.1, 2.1 * S, 8.7,
                        -BACK_T - BACK_PAD, -BACK_T))
    # 垫层跟随耳根的三个 R1.5 内角
    for ex, ey in [(-82.5, 45.75), (-82.5, -35.45), (-72.0, 46.25)]:
        sel = pad.edges("|Z").filter(
            lambda e, x=ex, y=ey: abs(e.Center().x - x) < 0.6 and abs(e.Center().y - y) < 0.6)
        pad = sel.fillet(R_INNER)
    base = base.union(pad)

# ===== A孔x4 (M2.5): 耳片2个4.5深, 套筒2个6.5深 (原装螺丝4/6 + 0.5余量) =====
for cx, cy, depth in [(-15.3, -8.45, 4.5), (15.7, -8.45, 6.5),
                      (15.7, 8.75, 6.5), (-15.3, 10.15, 4.5)]:
    base = base.cut(cyl(cx * S, cy * S, SCREW_D, TOP_Z - depth, TOP_Z + S))

# ===== B孔x4 (M2, 底孔⌀1.6), 螺柱顶面向下 6.5, 不打穿 =====
for sx, sy in STUD_XY:
    base = base.cut(cyl(sx, sy, STUD_HOLE_D, STUD_TOP - STUD_HOLE_DEPTH, STUD_TOP + 1))

# ===== PCIe挡板固定孔 C x2 (M2.5): 左端面水平, 盲孔深7.5 (原装7 + 0.5) =====
# 孔1: 耳片007端面正中心 (y=-40.85, z=端面Z向中心2.75); 孔2: 孔距90mm沿Y -> y=49.15 (耳片006上), 同z
BRACKET_HOLE_Z = (-BACK_T + TOP_Z) / 2   # 2.75
for hy in (-8.17 * S, -8.17 * S + 90.0):
    base = base.cut(cq.Workplane("YZ").circle(SCREW_D / 2).extrude(7.6).translate((-84.6, hy, BRACKET_HOLE_Z)))

# ===== 视觉模型: 84(Y) x 60(X) x 15.5 扣Fin件 (现货候选), 扣在热管槽上方, 仅视觉不参与加工 =====
# 鳍片长条沿Y; X中心=004槽右缘(-19.75)与CNC鳍片左缘(46.25)的中点=13.25, Y中心=base中心
KFIN_SX, KFIN_SY, KFIN_H = 60.0, 84.0, 15.5   # 现货尺寸 mm (X x Y x 高)
KFIN_CX = (-19.75 + 46.25) / 2                  # 13.25
KFIN_PITCH, KFIN_T, KFIN_BASE = 2.5, 0.4, 2.0  # 节距/料厚/底板厚 mm (视觉估计)
# 鳍片细节不建模, 用长方体占位
# ===== 交付件形状 (import 时也可用, 供出图脚本复用) =====
# 铜凸台: 独立铜片 45x35x2.1, 四角R0.5, 原点为自身中心底面
boss_part = rbox(0, 0, 9 * S, 7 * S, 0, BOSS_T, BOSS_EDGE_R)
# 无凸台铝板: 从base中减去凸台体积 -> 恢复凸台union之前的状态 (凸台是铜件, 不应在铝CNC件里)
plate_only = base.cut(rbox(1.75 * S, 1.5 * S, 9 * S, 7 * S, BOSS_TOP - BOSS_T, BOSS_TOP, BOSS_EDGE_R))

# ===== 导出: 无齿下单板; 带齿版只作本地调试, 不交付 =====
if __name__ == "__main__":
    ensure_dirs()
    if NO_FINS:
        step_path = RELEASE_DIR / 'U55N_heatsink_plate_no_fins.step'
        dxf_path = RELEASE_DIR / 'U55N_copper_boss_2mm.dxf'
        cq.exporters.export(plate_only, str(step_path))
        cq.exporters.export(boss_part.faces('<Z').wires().val(), str(dxf_path))
        print('PART:', step_path)
        print('COPPER:', dxf_path)
    else:
        ref_dir = OUT_DIR / 'reference'
        ref_dir.mkdir(exist_ok=True)
        cq.exporters.export(plate_only, str(ref_dir / 'heatsink_plate_finned.step'))
        print('REFERENCE:', ref_dir / 'heatsink_plate_finned.step')

    # 调试/装配可视化 (需要时置True): 完整base / 扣Fin占位 / 装配体, step+stl
    FULL_EXPORT = False
    if FULL_EXPORT:
        kfin = box(KFIN_CX, 0, KFIN_SX, KFIN_SY, -BACK_T - KFIN_H, -BACK_T)
        cq.exporters.export(base, str(OUT_DIR / 'heatsink.step'))
        cq.exporters.export(base, str(OUT_DIR / 'heatsink.stl'))
        cq.exporters.export(boss_part, str(OUT_DIR / 'part_boss_copper.stl'))
        cq.exporters.export(plate_only, str(OUT_DIR / 'heatsink_plate.stl'))
        cq.exporters.export(kfin, str(OUT_DIR / 'heatsink_kfin.step'))
        cq.exporters.export(cq.Compound.makeCompound([base.val(), kfin.val()]), str(OUT_DIR / 'heatsink_asm.step'))
        print('EXPORTED full set')
    print('volume mm^3:', round(base.val().Volume(), 1))
