
from MyUGNX import *
from 零件库 import *
import NXOpen

def curve_tests():
    """执行 MyCurve 类中的所有测试场景"""
    
    info("--- 启动 MyCurve 几何创建测试 ---")
    
    # ----------------------------------------------------
    # 1. 默认坐标系 (LCS = 全局坐标系) 测试
    # ----------------------------------------------------
    info("\n[TEST 1] 默认坐标系 (全局坐标系) 测试")
    default_curve_builder = MyCurve()  # 使用 LCS() 默认构造 → 标准世界坐标系

    default_curve_builder.create_line((0.0, 0.0, 0.0), (100.0, 0.0, 0.0))
    default_curve_builder.create_line((0.0, 0.0, 0.0), (0.0, 100.0, 0.0))
    default_curve_builder.create_line((0.0, 0.0, 0.0), (0.0, 0.0, 100.0))

    # 1.1 圆曲线测试 (使用元组输入)
    center_tuple = (10.0, 0.0, 0.0)
    circle_arc = default_curve_builder.create_circle(radius=5.0, center=center_tuple)
    info(f"  - 创建圆曲线: {circle_arc.Tag} (中心: {center_tuple} [元组])")

    # # 1.2 直线测试 (使用 Vec3 输入)
    # start_vec3 = Vec3(0.0, 0.0, 0.0)
    # end_vec3 = Vec3(0.0, 10.0, 0.0)
    # line = default_curve_builder.create_line(start_vec3, end_vec3)
    # Log(f"  - 创建直线: {line.Tag} (输入: Vec3)")

    # # 1.3 椭圆测试 (使用列表输入)
    # center_list = [0.0, -10.0, 0.0]
    # ellipse = default_curve_builder.create_ellipse(major=8.0, minor=4.0, center=center_list)
    # Log(f"  - 创建椭圆: {ellipse.Tag} (输入: List)")
    
    # # 1.4 Z 轴测试（注意：create_Z_axis 的 base_point 是局部坐标）
    # z_axis = default_curve_builder.create_Z_axis(base_point=center_tuple)
    # Log(f"  - 创建 Z 轴: {z_axis.Tag} (基点: {center_tuple})")


    # # ----------------------------------------------------
    # # 2. 自定义局部坐标系 (LCS) 测试
    # # ----------------------------------------------------
    # Log("\n[TEST 2] 自定义 LCS 测试 (LCS Z轴 = 全局 Y轴, X轴 = 全局 Z轴)")
    
    # # 构建自定义 LCS：
    # # - 原点: (50, 0, 0)
    # # - X轴: (0, 0, 1) → 全局 Z
    # # - Z轴: (0, 1, 0) → 全局 Y
    # # 注意：from_x_and_z 会自动正交化为右手系
    # custom_lcs = LCS.from_x_and_z(
    #     origin=Vec3(50.0, 0.0, 0.0),
    #     x_axis=Vec3(0.0, 0.0, 1.0),   # 局部 X = 全局 Z
    #     z_axis=Vec3(0.0, 1.0, 0.0)    # 局部 Z = 全局 Y
    # )
    
    # custom_curve_builder = MyCurve(lcs=custom_lcs)

    # # 2.1 圆曲线测试（在 LCS 的 XY 平面）
    # # 局部中心 (10, 0, 0) → 全局 = origin + 10 * x_axis = (50, 0, 0) + (0, 0, 10) = (50, 0, 10)
    # circle_in_lcs = custom_curve_builder.create_circle(radius=5.0, center=(10.0, 0.0, 0.0))
    # Log(f"  - 创建LCS圆: {circle_in_lcs.Tag} (局部中心(10,0,0) → 期望全局位置 (50, 0, 10))")
    
    # # 2.2 LCS X 轴测试（从原点沿局部 X 方向）
    # lcs_x_axis = custom_curve_builder.create_X_axis(base_point=(0.0, 0.0, 0.0))
    # Log(f"  - 创建 LCS X 轴: {lcs_x_axis.Tag} (应沿全局 Z 轴方向)")

    # # 2.3 LCS 直线测试
    # # 局部起点 (0,0,0) → 全局 (50, 0, 0)
    # # 局部终点 (10,10,0) → 全局 = origin + 10*x + 10*y
    # # 先计算 y_axis: z × x = (0,1,0) × (0,0,1) = (1,0,0)
    # # 所以全局终点 = (50,0,0) + 10*(0,0,1) + 10*(1,0,0) = (60, 0, 10)
    # line_in_lcs = custom_curve_builder.create_line((0.0, 0.0, 0.0), (10.0, 10.0, 0.0))
    # Log(f"  - 创建LCS直线: {line_in_lcs.Tag} (局部 (0,0,0) → (10,10,0); 期望全局终点 ≈ (60, 0, 10))")

    info("\n--- 所有测试完成，请在 NX 中检查几何结果 ---")

def polygon_tests():
    """执行 MyPolygon 和 PolygonCreator 的测试场景"""
    
    info("--- 启动 Polygon 几何创建测试 ---")
    
    # ----------------------------------------------------
    # 1. 默认坐标系 (LCS = 全局坐标系) 测试
    # ----------------------------------------------------
    info("\n[TEST 1] 默认坐标系 (全局坐标系) 测试")
    creator_default = PolygonCreator()
    
    MyCurve().create_line((0.0, 0.0, 0.0), (100.0, 0.0, 0.0))
    MyCurve().create_line((0.0, 0.0, 0.0), (0.0, 100.0, 0.0))
    MyCurve().create_line((0.0, 0.0, 0.0), (0.0, 0.0, 100.0))
    # 1.1 正五边形（中心在 (10, 0, 0)，半径 5）
    pentagon = creator_default.create_regular_polygon(
        radius=5.0,
        sides=5,
        center=(10.0, 0.0, 0.0)  # 元组输入
    )
    info(f"  - 创建正五边形: {len(pentagon.edges)} 条边 (中心: (10,0,0), 半径=5)")

    # 1.2 矩形（中心在 (-10, 0, 0)，宽 8，高 4）
    rect1 = creator_default.create_rectangle(
        x_width=8.0,
        y_width=4.0,
        center=[-10.0, 0.0, 0.0]  # 列表输入
    )
    info(f"  - 创建矩形: {len(rect1.edges)} 条边 (中心: (-10,0,0), 尺寸 8x4)")

    # 1.3 使用 Vec3 输入的正方形
    square = creator_default.create_regular_polygon(
        radius=3.0,
        sides=4,
        center=Vec3(0.0, 10.0, 0.0)
    )
    info(f"  - 创建正方形: {len(square.edges)} 条边 (中心: (0,10,0), 半径=3)")


    # ----------------------------------------------------
    # 2. 自定义局部坐标系 (LCS) 测试
    # ----------------------------------------------------
    info("\n[TEST 2] 自定义 LCS 测试 (LCS 原点=(50,0,0), X=全局Z, Z=全局Y)")
    
    # 构建自定义右手坐标系：
    # - 原点: (50, 0, 0)
    # - 局部 X 轴 = 全局 Z 轴 (0,0,1)
    # - 局部 Z 轴 = 全局 Y 轴 (0,1,0)
    # → 局部 Y 轴 = Z × X = (0,1,0) × (0,0,1) = (1,0,0)
    custom_lcs = LCS.from_x_and_z(
        origin=Vec3(50.0, 0.0, 0.0),
        x_axis=Vec3(0.0, 0.0, 1.0),
        z_axis=Vec3(0.0, 1.0, 0.0)
    )
    
    creator_custom = PolygonCreator(lcs=custom_lcs)

    # 2.1 在 LCS 中创建正三角形（局部中心 (5, 0, 0)）
    # 局部顶点在 XY 平面 → 全局平面由 LCS 的 X/Y 张成（即全局 Z/X 平面）
    # 局部中心 (5,0,0) → 全局 = origin + 5 * x_axis = (50,0,0) + (0,0,5) = (50, 0, 5)
    triangle = creator_custom.create_regular_polygon(
        radius=4.0,
        sides=3,
        center=(5.0, 0.0, 0.0)  # 局部坐标
    )
    info(f"  - 创建LCS正三角形: {len(triangle.edges)} 条边 (局部中心(5,0,0) → 期望全局位置 ≈ (50, 0, 5))")

    # 2.2 在 LCS 中创建矩形（局部中心原点）
    # 四个角点将在 LCS 的 XY 平面（即全局 Z-X 平面）上展开
    rect2 = creator_custom.create_rectangle(
        x_width=6.0,
        y_width=3.0,
        center=(0.0, 0.0, 0.0)
    )
    info(f"  - 创建LCS矩形: {len(rect2.edges)} 条边 (位于 LCS 的 XY 平面，即全局 Z-X 平面)")

    # 2.3 验证点获取（可选调试）
    first_point_local = triangle.get_points()[0]
    first_point_global = custom_lcs.local_to_global(first_point_local)
    info(f"    - 三角形第一个顶点局部坐标: {first_point_local}")
    info(f"    - 对应全局坐标: ({first_point_global.x:.2f}, {first_point_global.y:.2f}, {first_point_global.z:.2f})")


    info("\n--- 所有多边形测试完成，请在 NX 中检查几何结果 ---")

def test():
    MyCurve().create_line((0.0, 0.0, 0.0), (100.0, 0.0, 0.0))
    MyCurve().create_line((0.0, 0.0, 0.0), (0.0, 100.0, 0.0))
    MyCurve().create_line((0.0, 0.0, 0.0), (0.0, 0.0, 100.0))
    PolygonCreator().create_rectangle(20.0, 10.0)
    lcs=LCS(
        origin=Vec3(0.0, 0.0, 0.0),
        x_axis=Vec3(0.0, 0.0, 1.0),
        y_axis=Vec3(1.0, 0.0, 0.0),
        z_axis=Vec3(0.0, 1.0, 0.0)
    )
    MyCurve(lcs=lcs).create_line((100.0, 0.0, 0.0), (100.0, 50.0, 0.0))
    MyCurve(lcs=lcs).create_ellipse(20.0, 10.0)
    polygon=MyPolygon(lcs=lcs)
    polygon.add_point((100.0, 0.0, 0.0))
    polygon.add_point((100.0, 50.0, 0.0))
    polygon.add_point((0.0, 50.0, 0.0))
    polygon.add_point((0.0, 0.0, 0.0))
    polygon.create()
    PolygonCreator(lcs=lcs).create_regular_polygon(50.0, 6)
    pass

def basic_tests():
    """执行 basic.py 中所有基础几何体的创建测试"""
    
    info("--- 启动 Basic 几何体创建测试 ---")
    
    # ----------------------------------------------------
    # 1. 默认坐标系 (LCS = 全局坐标系) 测试
    # ----------------------------------------------------
    info("\n[TEST 1] 默认坐标系 (全局坐标系) 测试")

    # 1.1 圆柱体
    cyl = create_cylindrical_prism(
        radius=5.0,
        height=10.0,
        center=(0.0, 0.0, 0.0)
    )
    info(f"  - 创建圆柱体: Tag={cyl.Tag} (底面中心 (0,0,0), 高度沿 Z)")

    # 1.2 正六棱柱
    hex_prism = create_polygonal_prism(
        radius=4.0,
        height=8.0,
        num_sides=6,
        center=(15.0, 0.0, 0.0)
    )
    info(f"  - 创建六棱柱: Tag={hex_prism.Tag} (底面中心 (15,0,0))")

    # 1.3 圆台（截头圆锥）
    frustum = create_conical_frustum(
        bottom_radius=6.0,
        top_radius=3.0,
        height=12.0,
        center=(30.0, 0.0, 0.0)
    )
    info(f"  - 创建圆台: Tag={frustum.Tag} (底部中心 (30,0,0))")

    # 1.4 四棱台
    pyramid_frustum = create_polygonal_frustum(
        bottom_radius=5.0,
        top_radius=2.0,
        height=10.0,
        num_sides=4,
        center=(45.0, 0.0, 0.0)
    )
    info(f"  - 创建四棱台: Tag={pyramid_frustum.Tag} (底部中心 (45,0,0))")

    # 1.5 圆锥
    cone = create_cone(
        base_radius=5.0,
        height=15.0,
        center=(60.0, 0.0, 0.0)
    )
    info(f"  - 创建圆锥: Tag={cone.Tag} (底面中心 (60,0,0))")

    # 1.6 长方体
    box1 = create_box(
        x_length=8.0,
        y_length=5.0,
        z_length=10.0,
        center=(75.0, 0.0, 0.0)
    )
    info(f"  - 创建长方体: Tag={box1.Tag} (底面中心 (75,0,0))")


    # ----------------------------------------------------
    # 2. 自定义局部坐标系 (LCS) 测试
    # ----------------------------------------------------
    info("\n[TEST 2] 自定义 LCS 测试 (LCS 原点=(100,0,0), Z轴=全局Y轴)")
    
    # 构建倾斜坐标系：
    # - 原点: (100, 0, 0)
    # - 局部 Z 轴 = 全局 Y 轴 → 拉伸/高度方向将沿 Y
    # - 局部 X 轴 = 全局 X 轴（自动正交化）
    custom_lcs = LCS.from_origin_and_z(
        origin=Vec3(100.0, 0.0, 0.0),
        z_direction=Vec3(0.0, 1.0, 0.0),   # 高度沿全局 Y
        up_hint=Vec3(0.0, 0.0, 1.0)        # 提示 Y 为“上”
    )

    # 2.1 在倾斜 LCS 中创建圆柱 → 高度沿全局 Y
    tilted_cyl = create_cylindrical_prism(
        radius=4.0,
        height=12.0,
        center=(0.0, 0.0, 0.0),  # 局部原点
        lcs=custom_lcs
    )
    info(f"  - 创建倾斜圆柱: Tag={tilted_cyl.Tag} (高度应沿全局 Y 轴)")

    # 2.2 在同一 LCS 中创建长方体
    tilted_box = create_box(
        x_length=6.0,
        y_length=4.0,
        z_length=8.0,
        center=(0.0, 0.0, 0.0),
        lcs=custom_lcs
    )
    info(f"  - 创建倾斜长方体: Tag={tilted_box.Tag} (Z 高度沿全局 Y)")

    # 2.3 圆锥（旋转轴为 LCS Z = 全局 Y）
    tilted_cone = create_cone(
        base_radius=5.0,
        height=10.0,
        center=(0.0, 0.0, 0.0),
        lcs=custom_lcs
    )
    info(f"  - 创建倾斜圆锥: Tag={tilted_cone.Tag} (旋转轴沿全局 Y)")


    info("\n--- 所有基础几何体测试完成，请在 NX 中检查模型方向与位置 ---")
# 必须在 NX Python 环境中运行
if __name__ == "__main__":

    try: 
        pass
    except Exception as ex:
        # 如果在非 NX 环境中运行，或者导入出错
        info(f"\n[ERROR] 运行失败。请确认脚本在 NX 中执行，且导入路径正确。")
        info(f"导入/执行错误详情: {ex}")

