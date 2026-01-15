# -*- coding: utf-8 -*-
import NXOpen
import NXOpen.Features
import math


def create_full_circle(work_part, center_xyz, radius):
    """创建完整圆"""
    center = NXOpen.Point3d(center_xyz[0], center_xyz[1], center_xyz[2])
    x_dir = NXOpen.Vector3d(1.0, 0.0, 0.0)
    y_dir = NXOpen.Vector3d(0.0, 1.0, 0.0)
    circle = work_part.Curves.CreateArc(
        center, x_dir, y_dir, radius, 0.0, 2.0 * math.pi
    )
    return circle


def create_section_from_curve(work_part, curve):
    """将曲线转换为Section"""
    section = work_part.Sections.CreateSection(0.001, 0.001, 0.05)
    section.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyCurves)

    rule_opts = work_part.ScRuleFactory.CreateRuleOptions()
    rule_opts.SetSelectedFromInactive(False)
    rule = work_part.ScRuleFactory.CreateRuleBaseCurveDumb([curve], rule_opts)
    rule_opts.Dispose()

    help_pt = NXOpen.Point3d(0.0, 0.0, 0.0)
    section.AddToSection(
        [rule],
        NXOpen.NXObject.Null,
        NXOpen.NXObject.Null,
        NXOpen.NXObject.Null,
        help_pt,
        NXOpen.Section.Mode.Create,
        False
    )
    rule.Dispose()
    return section


def loft_two_sections(work_part, sec1, sec2):
    """Loft两个Section生成实体"""
    builder = work_part.Features.CreateThroughCurvesBuilder(None)
    builder.SectionsList.Append(sec1)
    builder.SectionsList.Append(sec2)
    builder.PatchType = builder.PatchTypes.Multiple
    builder.BodyPreference = builder.BodyPreferenceTypes.Solid

    feature = builder.CommitFeature()
    builder.Destroy()
    return feature


def hide_curves(circles):
    """隐藏曲线"""
    if not circles:
        return
    
    session = NXOpen.Session.GetSession()
    
    try:
        session.DisplayManager.BlankObjects(circles)
    except:
        pass


def create_cylinder(work_part, center_x, center_y, center_z, radius, height, direction="down"):
    """
    创建圆柱体
    
    参数:
    - work_part: 工作部件
    - center_x: 中心点X坐标
    - center_y: 中心点Y坐标
    - center_z: 中心点Z坐标
    - radius: 半径
    - height: 高度
    - direction: 拉伸方向，"down"向下拉伸，"up"向上拉伸
    
    返回:
    - 创建的圆柱体特征
    """
    try:
        # 创建圆柱体构建器
        cyl_builder = work_part.Features.CreateCylinderBuilder(None)
        
        # 根据方向调整起始点和方向向量
        if direction == "down":
            # 向下拉伸：起始点在原位置，向负Z方向拉伸
            start_point = NXOpen.Point3d(center_x, center_y, center_z)
            direction_vector = NXOpen.Vector3d(0.0, 0.0, -1.0)
        elif direction == "up":
            # 向上拉伸：起始点在原位置，向正Z方向拉伸
            start_point = NXOpen.Point3d(center_x, center_y, center_z)
            direction_vector = NXOpen.Vector3d(0.0, 0.0, 1.0)
        else:  # custom - 可以指定任意方向
            start_point = NXOpen.Point3d(center_x, center_y, center_z)
            direction_vector = direction  # direction应该是Vector3d对象
        
        # 设置圆柱参数
        cyl_builder.Origin = start_point
        cyl_builder.Diameter.RightHandSide = str(radius * 2)
        cyl_builder.Height.RightHandSide = str(height)
        cyl_builder.Direction = direction_vector
        
        # 创建圆柱体
        cylinder_feature = cyl_builder.CommitFeature()
        
        # 销毁构建器
        cyl_builder.Destroy()
        
        return cylinder_feature
        
    except Exception as e:
        print(f"创建圆柱体时出错: {str(e)}")
        raise


def create_conical_frustum_with_cylinders_extended(bottom_center_x, bottom_center_y, bottom_center_z, 
                                                   bottom_r, top_r, 
                                                   bottom_cylinder_height=40.0, 
                                                   bottom_cylinder2_height=40.0,
                                                   bottom_cylinder2_radius=None,  # 新增：最底部圆柱半径
                                                   top_cylinder_height=40.0, 
                                                   z_offset=1.867):
    """
    创建圆台并在底部添加两个圆柱体、顶部添加一个圆柱体
    最底部的圆柱半径可以不同于上面的圆柱
    
    参数:
    - bottom_center_x: 底圆中心的X坐标
    - bottom_center_y: 底圆中心的Y坐标  
    - bottom_center_z: 底圆中心的Z坐标
    - bottom_r: 底圆半径（也是第一个底部圆柱的半径）
    - top_r: 顶圆半径（也是顶部圆柱的半径）
    - bottom_cylinder_height: 第一个底部圆柱体高度（直接连接圆台）
    - bottom_cylinder2_height: 第二个底部圆柱体高度（在最下方）
    - bottom_cylinder2_radius: 第二个底部圆柱体半径（最底部的圆柱）
    - top_cylinder_height: 顶部圆柱体高度
    - z_offset: 圆台高度（顶圆Z坐标偏移量）
    
    返回:
    - (frustum, bottom_cylinder1, bottom_cylinder2, top_cylinder) 创建的特征
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    
    # 如果未指定最底部圆柱半径，则使用默认值（与上面圆柱相同）
    if bottom_cylinder2_radius is None:
        bottom_cylinder2_radius = bottom_r

    try:
        # ========== 第一步：创建圆台 ==========
        print(f"正在创建圆台...")
        print(f"底圆中心: ({bottom_center_x}, {bottom_center_y}, {bottom_center_z})")
        print(f"底圆半径: {bottom_r}, 顶圆半径: {top_r}, 圆台高度: {z_offset}")
        
        # 创建底圆（第一个圆）
        bottom_center = (bottom_center_x, bottom_center_y, bottom_center_z)
        circle_bottom = create_full_circle(work_part, bottom_center, bottom_r)
        
        # 创建顶圆（第二个圆），XY坐标相同，Z坐标增加z_offset
        top_center = (bottom_center_x, bottom_center_y, bottom_center_z + z_offset)
        circle_top = create_full_circle(work_part, top_center, top_r)
        
        circles = [circle_bottom, circle_top]

        # 转换为Section
        sec_bottom = create_section_from_curve(work_part, circle_bottom)
        sec_top = create_section_from_curve(work_part, circle_top)

        # Loft放样创建圆台
        frustum = loft_two_sections(work_part, sec_bottom, sec_top)
        print(f"✓ 圆台创建完成")
        
        # 隐藏圆曲线
        hide_curves(circles)
        
        # ========== 第二步：创建第一个底部圆柱体（直接连接圆台） ==========
        print(f"\n正在创建第一个底部圆柱体（连接圆台）...")
        print(f"中心点: ({bottom_center_x}, {bottom_center_y}, {bottom_center_z})")
        print(f"半径: {bottom_r}, 高度: {bottom_cylinder_height}, 方向: 向下")
        
        bottom_cylinder1 = create_cylinder(
            work_part=work_part,
            center_x=bottom_center_x,
            center_y=bottom_center_y,
            center_z=bottom_center_z,
            radius=bottom_r,
            height=bottom_cylinder_height,
            direction="down"
        )
        print(f"✓ 第一个底部圆柱体创建完成")
        
        # ========== 第三步：创建第二个底部圆柱体（在最下方） ==========
        print(f"\n正在创建第二个底部圆柱体（在最下方）...")
        # 起始点Z坐标 = bottom_center_z - 第一个圆柱体的高度
        cylinder2_start_z = bottom_center_z - bottom_cylinder_height
        print(f"起始点Z坐标计算: {bottom_center_z} - {bottom_cylinder_height} = {cylinder2_start_z}")
        print(f"中心点: ({bottom_center_x}, {bottom_center_y}, {cylinder2_start_z})")
        print(f"半径: {bottom_cylinder2_radius} (不同于上面的半径: {bottom_r})")
        print(f"高度: {bottom_cylinder2_height}, 方向: 向下")
        
        bottom_cylinder2 = create_cylinder(
            work_part=work_part,
            center_x=bottom_center_x,
            center_y=bottom_center_y,
            center_z=cylinder2_start_z,
            radius=bottom_cylinder2_radius,  # 使用指定的不同半径
            height=bottom_cylinder2_height,
            direction="down"
        )
        print(f"✓ 第二个底部圆柱体创建完成")
        print(f"  注意：这个圆柱体半径({bottom_cylinder2_radius})不同于上面的圆柱半径({bottom_r})")
        
        # ========== 第四步：创建顶部圆柱体 ==========
        print(f"\n正在创建顶部圆柱体...")
        top_z = bottom_center_z + z_offset
        print(f"中心点: ({bottom_center_x}, {bottom_center_y}, {top_z})")
        print(f"半径: {top_r}, 高度: {top_cylinder_height}, 方向: 向上")
        
        top_cylinder = create_cylinder(
            work_part=work_part,
            center_x=bottom_center_x,
            center_y=bottom_center_y,
            center_z=top_z,
            radius=top_r,
            height=top_cylinder_height,
            direction="up"
        )
        print(f"✓ 顶部圆柱体创建完成")
        
        # ========== 第五步：总结结构 ==========
        print(f"\n" + "=" * 60)
        print(f"结构总结：")
        print(f"  1. 最下方：第二个底部圆柱体")
        print(f"    起始Z: {cylinder2_start_z:.2f}, 高度: {bottom_cylinder2_height:.2f}, 半径: {bottom_cylinder2_radius:.2f}")
        print(f"  2. 中间：第一个底部圆柱体")
        print(f"    起始Z: {bottom_center_z:.2f}, 高度: {bottom_cylinder_height:.2f}, 半径: {bottom_r:.2f}")
        print(f"  3. 中间：圆台")
        print(f"    底部Z: {bottom_center_z:.2f}, 顶部Z: {top_z:.2f}, 高度: {z_offset:.2f}")
        print(f"    底部半径: {bottom_r:.2f}, 顶部半径: {top_r:.2f}")
        print(f"  4. 最上方：顶部圆柱体")
        print(f"    起始Z: {top_z:.2f}, 高度: {top_cylinder_height:.2f}, 半径: {top_r:.2f}")
        print(f"总高度: {bottom_cylinder2_height + bottom_cylinder_height + z_offset + top_cylinder_height:.2f}")
        print("=" * 60)
        
        # ========== 第六步：刷新显示 ==========
        print(f"\n刷新显示...")
        work_part.ModelingViews.WorkView.Fit()
        print(f"✓ 所有特征创建完成！")
        
        return frustum, bottom_cylinder1, bottom_cylinder2, top_cylinder
        
    except Exception as e:
        print(f"创建过程中出错: {str(e)}")
        raise


def create_conical_frustum_with_cylinders_extended_custom(bottom_center_x, bottom_center_y, bottom_center_z, 
                                                         bottom_r, top_r, 
                                                         bottom_cylinder1_params=None,
                                                         bottom_cylinder2_params=None,
                                                         top_cylinder_params=None,
                                                         z_offset=1.867):
    """
    创建圆台并在底部添加两个圆柱体、顶部添加一个圆柱体（可自定义更多参数）
    最底部的圆柱半径可以不同于上面的圆柱
    
    参数:
    - bottom_center_x: 底圆中心的X坐标
    - bottom_center_y: 底圆中心的Y坐标  
    - bottom_center_z: 底圆中心的Z坐标
    - bottom_r: 底圆半径（默认用于第一个底部圆柱）
    - top_r: 顶圆半径（默认用于顶部圆柱）
    - bottom_cylinder1_params: 第一个底部圆柱体参数 {"height": 40.0, "radius": None}
    - bottom_cylinder2_params: 第二个底部圆柱体参数 {"height": 40.0, "radius": None}
    - top_cylinder_params: 顶部圆柱体参数 {"height": 40.0, "radius": None}
    - z_offset: 圆台高度（顶圆Z坐标偏移量）
    
    返回:
    - (frustum, bottom_cylinder1, bottom_cylinder2, top_cylinder) 创建的特征
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    
    # 设置默认参数
    if bottom_cylinder1_params is None:
        bottom_cylinder1_params = {"height": 40.0, "radius": bottom_r}
    if bottom_cylinder2_params is None:
        bottom_cylinder2_params = {"height": 40.0, "radius": bottom_r}  # 默认与上面相同
    if top_cylinder_params is None:
        top_cylinder_params = {"height": 40.0, "radius": top_r}
    
    # 确保半径被设置
    if bottom_cylinder1_params.get("radius") is None:
        bottom_cylinder1_params["radius"] = bottom_r
    if bottom_cylinder2_params.get("radius") is None:
        bottom_cylinder2_params["radius"] = bottom_r  # 默认与上面相同
    if top_cylinder_params.get("radius") is None:
        top_cylinder_params["radius"] = top_r

    try:
        # ========== 第一步：创建圆台 ==========
        print(f"正在创建圆台...")
        
        # 创建底圆（第一个圆）
        bottom_center = (bottom_center_x, bottom_center_y, bottom_center_z)
        circle_bottom = create_full_circle(work_part, bottom_center, bottom_r)
        
        # 创建顶圆（第二个圆），XY坐标相同，Z坐标增加z_offset
        top_center = (bottom_center_x, bottom_center_y, bottom_center_z + z_offset)
        circle_top = create_full_circle(work_part, top_center, top_r)
        
        circles = [circle_bottom, circle_top]

        # 转换为Section
        sec_bottom = create_section_from_curve(work_part, circle_bottom)
        sec_top = create_section_from_curve(work_part, circle_top)

        # Loft放样创建圆台
        frustum = loft_two_sections(work_part, sec_bottom, sec_top)
        print(f"✓ 圆台创建完成，高度: {z_offset}")
        print(f"  底部半径: {bottom_r}, 顶部半径: {top_r}")
        
        # 隐藏圆曲线
        hide_curves(circles)
        
        # ========== 第二步：创建第一个底部圆柱体 ==========
        print(f"\n正在创建第一个底部圆柱体...")
        print(f"半径: {bottom_cylinder1_params['radius']}, 高度: {bottom_cylinder1_params['height']}")
        bottom_cylinder1 = create_cylinder(
            work_part=work_part,
            center_x=bottom_center_x,
            center_y=bottom_center_y,
            center_z=bottom_center_z,
            radius=bottom_cylinder1_params["radius"],
            height=bottom_cylinder1_params["height"],
            direction="down"
        )
        print(f"✓ 第一个底部圆柱体创建完成")
        
        # ========== 第三步：创建第二个底部圆柱体 ==========
        print(f"\n正在创建第二个底部圆柱体（最底部）...")
        # 起始点Z坐标 = bottom_center_z - 第一个圆柱体的高度
        cylinder2_start_z = bottom_center_z - bottom_cylinder1_params["height"]
        
        # 检查半径是否相同
        radius_comparison = ""
        if bottom_cylinder2_params["radius"] != bottom_cylinder1_params["radius"]:
            radius_comparison = f" (不同于上面的半径: {bottom_cylinder1_params['radius']})"
        
        print(f"半径: {bottom_cylinder2_params['radius']}{radius_comparison}")
        print(f"高度: {bottom_cylinder2_params['height']}")
        
        bottom_cylinder2 = create_cylinder(
            work_part=work_part,
            center_x=bottom_center_x,
            center_y=bottom_center_y,
            center_z=cylinder2_start_z,
            radius=bottom_cylinder2_params["radius"],  # 可以设置不同的半径
            height=bottom_cylinder2_params["height"],
            direction="down"
        )
        print(f"✓ 第二个底部圆柱体创建完成")
        
        # ========== 第四步：创建顶部圆柱体 ==========
        print(f"\n正在创建顶部圆柱体...")
        top_z = bottom_center_z + z_offset
        print(f"半径: {top_cylinder_params['radius']}, 高度: {top_cylinder_params['height']}")
        
        top_cylinder = create_cylinder(
            work_part=work_part,
            center_x=bottom_center_x,
            center_y=bottom_center_y,
            center_z=top_z,
            radius=top_cylinder_params["radius"],
            height=top_cylinder_params["height"],
            direction="up"
        )
        print(f"✓ 顶部圆柱体创建完成")
        
        # ========== 第五步：刷新显示 ==========
        print(f"\n刷新显示...")
        work_part.ModelingViews.WorkView.Fit()
        print(f"✓ 所有特征创建完成！")
   
        
        return frustum, bottom_cylinder1, bottom_cylinder2, top_cylinder
        
    except Exception as e:
        print(f"创建过程中出错: {str(e)}")
        raise


# 主函数示例
# 主函数示例
if __name__ == "__main__":
    print("开始创建带三个圆柱体的圆台结构（每个圆柱半径和高度可自定义）...")
    print("=" * 60)
    
    # 示例1：创建基本结构，每个圆柱都有不同的半径和高度
    print("示例1：创建自定义结构")
    print("-" * 40)
    
    frustum1, bottom_cyl1, bottom_cyl2, top_cyl1 = create_conical_frustum_with_cylinders_extended_custom(
        bottom_center_x=10.0,
        bottom_center_y=10.0,
        bottom_center_z=10.0,
        bottom_r=1.5,     # 圆台底部半径
        top_r=1.0,        # 圆台顶部半径
        
        # 第一个底部圆柱体参数（连接圆台的圆柱）
        bottom_cylinder1_params={
            "height": 82.0,     # 高度
            "radius": 1.5       # 半径
        },
        
        # 第二个底部圆柱体参数（最底部的圆柱）
        bottom_cylinder2_params={
            "height": 4.0,     # 高度
            "radius": 3.0       # 半径（可以不同）
        },
        
        # 顶部圆柱体参数
        top_cylinder_params={
            "height": 72.0,     # 高度
            "radius": 1.0       # 半径
        },
        
        z_offset=1.867          # 圆台高度
    )
    
