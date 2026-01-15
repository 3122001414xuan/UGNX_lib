# 导入NX Open API和数学库
import NXOpen
import NXOpen.Features
import math

def create_disk_with_boss(z=0.0,
                          D_boss=30.0,   # 小凸台直径
                          D_disk=60.0,   # 大圆盘直径
                          H_boss=15.0,   # 凸台高度
                          H_disk=30.0,   # 圆盘厚度
                          Rc=10.0,       # 通孔半径
                          color_name="Medium Azure"):  # NX颜色名称
    """
    创建带凸台和通孔的圆盘零件
    参数:
        z: 底面Z坐标
        D_boss: 凸台直径
        D_disk: 圆盘直径
        H_boss: 凸台高度
        H_disk: 圆盘厚度
        Rc: 通孔半径
        color_name: NX颜色名称
    """
    # 获取NX会话和工作部件
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    # 计算通孔总高度（凸台高度+圆盘厚度）
    Hc = H_boss + H_disk

    # ================================================================
    # 1) 创建底部圆盘（大直径部分）
    # ================================================================
    # 创建圆柱体构建器
    disk_builder = work_part.Features.CreateCylinderBuilder(None)
    # 设置底面中心点
    disk_builder.Origin = NXOpen.Point3d(0.0, 0.0, z)
    # 设置直径
    disk_builder.Diameter.RightHandSide = str(D_disk)
    # 设置高度
    disk_builder.Height.RightHandSide = str(H_disk)
    # 设置拉伸方向（Z轴正向）
    disk_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
    # 提交特征创建
    disk_feat = disk_builder.CommitFeature()
    # 销毁构建器释放资源
    disk_builder.Destroy()
    # 获取圆盘的实体
    disk_body = disk_feat.GetBodies()[0]

    # ================================================================
    # 2) 创建上部凸台（小直径部分）
    # ================================================================
    boss_builder = work_part.Features.CreateCylinderBuilder(None)
    # 设置凸台底面中心点（在圆盘顶面上）
    boss_builder.Origin = NXOpen.Point3d(0.0, 0.0, z + H_disk)
    boss_builder.Diameter.RightHandSide = str(D_boss)
    boss_builder.Height.RightHandSide = str(H_boss)
    boss_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
    boss_feat = boss_builder.CommitFeature()
    boss_builder.Destroy()
    boss_body = boss_feat.GetBodies()[0]

    # ================================================================
    # 3) 布尔合并：圆盘 + 凸台
    # ================================================================
    unite_builder = work_part.Features.CreateBooleanBuilder(None)
    # 设置操作为合并
    unite_builder.Operation = NXOpen.Features.Feature.BooleanType.Unite
    # 设置目标体（圆盘）
    unite_builder.Target = disk_body
    # 添加工具体（凸台）
    unite_builder.Tools.Add(boss_body)
    unite_feat = unite_builder.CommitFeature()
    unite_builder.Destroy()
    # 获取合并后的主体
    main_body = unite_feat.GetBodies()[0]

    # ================================================================
    # 4) 创建通孔圆柱
    # ================================================================
    hole_builder = work_part.Features.CreateCylinderBuilder(None)
    # 通孔从底面开始
    hole_builder.Origin = NXOpen.Point3d(0.0, 0.0, z)
    # 通孔直径 = 2 * 半径
    hole_builder.Diameter.RightHandSide = str(Rc * 2.0)
    # 通孔高度 = 凸台高度 + 圆盘厚度
    hole_builder.Height.RightHandSide = str(Hc)
    hole_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
    hole_feat = hole_builder.CommitFeature()
    hole_builder.Destroy()
    hole_body = hole_feat.GetBodies()[0]

    # ================================================================
    # 5) 布尔减去：主体 - 通孔
    # ================================================================
    subtract_builder = work_part.Features.CreateBooleanBuilder(None)
    # 设置操作为减去
    subtract_builder.Operation = NXOpen.Features.Feature.BooleanType.Subtract
    # 设置目标体（合并后的主体）
    subtract_builder.Target = main_body
    # 添加工具体（通孔圆柱）
    subtract_builder.Tools.Add(hole_body)
    final_feat = subtract_builder.CommitFeature()
    subtract_builder.Destroy()

    # ================================================================
    # 6) 为所有相关特征着色
    # ================================================================
    # 需要着色的特征列表
    features_to_color = [disk_feat, boss_feat, unite_feat, final_feat]

    # 创建颜色特征构建器
    color_builder = work_part.Features.CreateColorFeatureBuilder()
    # 查找指定颜色
    try:
        color_builder.Color = work_part.Colors.Find(color_name)
        # 添加要着色的特征
        color_builder.SelectFeature.Add(features_to_color)
        color_builder.Commit()
        color_builder.Destroy()
    except:
        # 如果颜色未找到，使用默认颜色
        print(f"⚠ 颜色 '{color_name}' 未找到，使用默认颜色。")

    # 调整视图到合适大小
    work_part.ModelingViews.WorkView.Fit()
    print(f"完成：圆盘+凸台+通孔已创建在Z={z}位置，颜色 = {color_name}。")

def create_hex_body(center=(0.0, 0.0, 0.0), radius=40.0, height=10.0, hole_radius=5.0):
    """
    创建带通孔的六边形体
    参数:
        center: 中心坐标 (x, y, z)
        radius: 六边形外接圆半径
        height: 六边形体高度
        hole_radius: 中心通孔半径
    """
    session = NXOpen.Session.GetSession()
    workPart = session.Parts.Work

    # 解析中心坐标
    cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
    # 计算六边形体底面Z坐标（中心向下偏移高度的一半）
    base_z = cz - height / 2.0

    # ================================================================
    # ① 创建六边形截面顶点
    # ================================================================
    pts = []
    for i in range(6):
        # 计算每个顶点的角度（60度递增）
        ang = math.radians(60 * i)
        # 计算顶点坐标
        pts.append(NXOpen.Point3d(
            cx + radius * math.cos(ang),  # X坐标
            cy + radius * math.sin(ang),  # Y坐标
            base_z                        # Z坐标（底面）
        ))

    # 创建六条边线
    lines = []
    for i in range(6):
        # 连接相邻顶点创建直线
        lines.append(workPart.Curves.CreateLine(pts[i], pts[(i + 1) % 6]))

    # ================================================================
    # ② 拉伸创建六边形体
    # ================================================================
    # 创建拉伸构建器
    extrudeBuilder = workPart.Features.CreateExtrudeBuilder(NXOpen.Features.Feature.Null)
    # 创建截面
    section = workPart.Sections.CreateSection(0.001, 0.001, 0.05)
    extrudeBuilder.Section = section

    # 将六条边线添加到截面
    for ln in lines:
        ruleOpt = workPart.ScRuleFactory.CreateRuleOptions()
        # 创建基于曲线的规则
        rule = workPart.ScRuleFactory.CreateRuleBaseCurveDumb([ln], ruleOpt)
        # 将规则添加到截面
        section.AddToSection([rule], None, None, None,
                             NXOpen.Point3d(cx, cy, base_z),  # 截面参考点
                             NXOpen.Section.Mode.Create, False)
        ruleOpt.Dispose()

    # 设置拉伸方向（Z轴正向）
    extrudeBuilder.Direction = workPart.Directions.CreateDirection(
        NXOpen.Point3d(cx, cy, base_z),
        NXOpen.Vector3d(0.0, 0.0, 1.0),
        NXOpen.SmartObject.UpdateOption.WithinModeling
    )
    # 设置拉伸高度
    extrudeBuilder.Limits.EndExtend.Value.SetFormula(str(height))

    # 提交拉伸特征
    feat_hex = extrudeBuilder.CommitFeature()
    # 获取六边形实体
    hex_body = feat_hex.GetBodies()[0]
    extrudeBuilder.Destroy()

    # 隐藏六条边线（不再需要显示）
    for ln in lines:
        ln.Blank()

    # ================================================================
    # ③ 创建中心通孔圆柱
    # ================================================================
    # 创建圆柱体构建器（用于通孔）
    hole_cyl = workPart.Features.CreateCylinderBuilder(None)
    # 设置底面中心点（与六边形体底面相同）
    hole_cyl.Origin = NXOpen.Point3d(cx, cy, base_z)
    # 设置通孔直径
    hole_cyl.Diameter.RightHandSide = str(hole_radius * 2)
    # 设置通孔高度（贯穿整个六边形体）
    hole_cyl.Height.RightHandSide = str(height)
    hole_cyl.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)

    # 提交通孔特征
    feat_hole = hole_cyl.CommitFeature()
    # 获取通孔实体
    hole_body = feat_hole.GetBodies()[0]
    hole_cyl.Destroy()

    # ================================================================
    # ④ 布尔减去：六边形体 - 圆柱孔
    # ================================================================
    boolean_builder = workPart.Features.CreateBooleanBuilder(None)
    # 设置操作为减去
    boolean_builder.Operation = NXOpen.Features.Feature.BooleanType.Subtract
    # 设置目标体（六边形体）
    boolean_builder.Target = hex_body
    # 添加工具体（通孔圆柱）
    boolean_builder.Tools.Add(hole_body)
    boolean_builder.CommitFeature()
    boolean_builder.Destroy()

    print(f"成功：六边形体已以 {center} 为中心生成，并挖出通孔（半径 {hole_radius}）")
    return hex_body

def create_cylinder(radius=5.0, height=100.0, color_name="Medium Azure"):
    """
    创建简单圆柱体
    参数:
        radius: 圆柱半径
        height: 圆柱高度
        color_name: NX颜色名称
    """
    # 获取当前NX会话和工作零件
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    # 创建圆柱体构建器
    cyl_builder = work_part.Features.CreateCylinderBuilder(None)

    # 设置圆柱底面中心点（固定在Z=20.0）
    cyl_builder.Origin = NXOpen.Point3d(0.0, 0.0, 20.0)

    # 设置直径（半径*2）和高度
    cyl_builder.Diameter.RightHandSide = str(radius * 2)
    cyl_builder.Height.RightHandSide = str(height)

    # 设置拉伸方向沿Z轴
    cyl_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)

    # 创建圆柱体特征
    cylinder_feature = cyl_builder.CommitFeature()

    # 销毁构建器释放资源
    cyl_builder.Destroy()

    # 尝试为圆柱体着色
    try:
        color_builder = work_part.Features.CreateColorFeatureBuilder()
        color_builder.Color = work_part.Colors.Find(color_name)
        color_builder.SelectFeature.Add(cylinder_feature)
        color_builder.Commit()
        color_builder.Destroy()
    except:
        # 如果颜色未找到，跳过着色并提示
        print(f"⚠ 颜色 '{color_name}' 未找到，已跳过上色。")

# ================================================================
# 主程序：创建所有零件（对称结构）
# ================================================================


# 1. 创建红色圆柱体（主轴）
# 半径4.0，高度265.6，从Z=20开始向上延伸
create_cylinder(radius=4.0, height=265.6, color_name="Red")
print("✓ 创建主轴圆柱体")

# 2. 创建底部带孔的六边形体（下方螺母/垫片）
# 中心在(0,0,12.6)，半径8.1797，高度4.0，孔半径4.0
create_hex_body(center=(0.0, 0.0, 10.60 + 4.0/2), radius=8.1797, height=4.0, hole_radius=4.0)
print("✓ 创建底部六边形体")

# 3. 创建第一个带凸台的圆盘（底部零件）
# 底面在Z=0，凸台直径11.0，圆盘直径13.8，通孔半径4.0
create_disk_with_boss(
    z=0.0,
    D_boss=11.0,      # 内圈凸台直径
    D_disk=13.8,      # 外圈盘直径
    H_boss=0.90,      # 凸台高度
    H_disk=2.0,       # 盘厚度
    Rc=4.0,           # 通孔半径
    color_name="Medium Azure"  # 中天蓝色
)
print("✓ 创建底部圆盘零件")

# 4. 创建第二个带凸台的圆盘（中部零件）
# 底面在Z=2.90，凸台直径14.0，圆盘直径11.40，通孔半径4.0
# 注意：凸台高度17.1 (4.70+4.0+8.4)
create_disk_with_boss(
    z=2.90,
    D_boss=14.0,      # 内圈凸台直径
    D_disk=11.40,     # 外圈盘直径
    H_boss=4.70+4.0+8.4,  # 凸台高度（17.1）
    H_disk=3.0,       # 盘厚度
    Rc=4.0,           # 通孔半径
    color_name="Gold" # 金色
)
print("✓ 创建中部圆盘零件")

# ================================================================
# 对称部分：创建上方的对称结构
# ================================================================



# 6. 创建对称的顶部圆盘零件（与中部零件对称）
# 计算位置：主轴顶部 - 3.0（圆盘厚度）- 17.1（凸台高度）= 265.5
create_disk_with_boss(
    z=274.6,
    D_boss=11.4,      # 内圈凸台直径
    D_disk=14.0,     # 外圈盘直径
    H_boss=3.0,  # 凸台高度（17.1）
    H_disk=4.70+4.0+8.4,       # 盘厚度
    Rc=4.0,           # 通孔半径
    color_name="Gold" # 金色
)

# 六边形体中心应该在顶部支撑零件的顶部中心
create_hex_body(
    center=(0.0, 0.0, 283.),  # 287.6是顶部支撑零件的顶面
    radius=8.1797,
    height=4.0,
    hole_radius=4.0
)

# 如果需要完全对称，可以在最顶部再添加一个圆盘
create_disk_with_boss(
    z=294.7,  # 287.6 + 2.0（六边形体厚度）= 289.6
    D_boss=14.0,
    D_disk=11.4,
    H_boss=0.90,
    H_disk=2.0,
    Rc=4.0,
    color_name="Medium Azure"
)