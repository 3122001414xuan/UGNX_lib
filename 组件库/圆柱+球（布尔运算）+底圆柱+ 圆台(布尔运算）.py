# -*- coding: utf-8 -*-
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import math


class ChamferTool:
    """ChamferTool 工具类，用于对边进行斜角处理"""

    def __init__(self, work_part):
        self.work_part = work_part

    def chamfer_edges(self, edges, distance, angle=45.0):
        if not edges:
            return None

        apexRangeChamferBuilder = (
            self.work_part.Features
            .DetailFeatureCollection
            .CreateApexRangeChamferBuilder(
                NXOpen.Features.ApexRangeChamfer.Null
            )
        )

        try:
            edge_manager = apexRangeChamferBuilder.EdgeManager
            chamferEdgeChainSetBuilder = edge_manager.CreateChamferEdgeChainSetBuilder()

            chamferEdgeChainSetBuilder.Distance1.SetFormula(str(distance))
            chamferEdgeChainSetBuilder.Distance2.SetFormula(str(distance))
            chamferEdgeChainSetBuilder.Angular.SetFormula(str(angle))

            scCollector = chamferEdgeChainSetBuilder.Edges

            rules = []
            for edge in edges:
                opt = self.work_part.ScRuleFactory.CreateRuleOptions()
                opt.SetSelectedFromInactive(False)

                rule = self.work_part.ScRuleFactory.CreateRuleEdgeTangent(
                    edge,
                    NXOpen.Edge.Null,
                    False,
                    0.05,
                    True,
                    False,
                    opt
                )
                rules.append(rule)
                opt.Dispose()

            scCollector.ReplaceRules(rules, False)
            apexRangeChamferBuilder.EdgeManager.EdgeChainSetList.Append(
                chamferEdgeChainSetBuilder
            )

            apexRangeChamferBuilder.Tolerance = 0.001
            return apexRangeChamferBuilder.Commit()

        finally:
            if 'chamferEdgeChainSetBuilder' in locals():
                chamferEdgeChainSetBuilder.Destroy()
            apexRangeChamferBuilder.Destroy()

    def find_edges_of_face_z(self, face, z_value, tol=1e-3):
        edges = []
        for edge in face.GetEdges():
            p1, p2 = edge.GetVertices()
            if (
                    math.isclose(p1.Z, z_value, abs_tol=tol) or
                    math.isclose(p2.Z, z_value, abs_tol=tol)
            ):
                edges.append(edge)
        return edges

    def find_body_edges_at_z(self, body, z_value, tol=1e-3):
        edges = []
        for face in body.GetFaces():
            edges.extend(self.find_edges_of_face_z(face, z_value, tol))
        return edges

    def find_cylinder_top_bottom_edges(self, body, radius, center_x, center_y, tol=1e-3):
        top_edges = []
        bottom_edges = []

        faces = list(body.GetFaces())
        cylinder_faces = [
            f for f in faces
            if hasattr(f, 'GeometryType') and
               f.GeometryType == NXOpen.Face.GeometryTypes.Cylinder
        ]

        if cylinder_faces:
            for face in cylinder_faces:
                surface = face.GetSurface()
                if surface.SurfaceType != NXOpen.Surface.SurfaceTypes.Cylinder:
                    continue

                axis_dir = surface.AxisDirection
                if not (
                        math.isclose(axis_dir.X, 0, abs_tol=tol) and
                        math.isclose(axis_dir.Y, 0, abs_tol=tol)
                ):
                    continue

                face_z_min, face_z_max = self.get_face_z_range(face)

                for edge in face.GetEdges():
                    if not self.is_circular_edge(edge, radius, center_x, center_y, tol):
                        continue

                    z_val = edge.GetVertices()[0].Z
                    if math.isclose(z_val, face_z_max, abs_tol=tol):
                        top_edges.append(edge)
                    elif math.isclose(z_val, face_z_min, abs_tol=tol):
                        bottom_edges.append(edge)

        else:
            all_vertices = []
            for face in faces:
                for edge in face.GetEdges():
                    all_vertices.extend(edge.GetVertices())

            if all_vertices:
                z_vals = [v.Z for v in all_vertices]
                min_z, max_z = min(z_vals), max(z_vals)

                top_edges = self.find_body_edges_at_z(body, max_z, tol)
                bottom_edges = self.find_body_edges_at_z(body, min_z, tol)

                top_edges = [
                    e for e in top_edges
                    if self.is_circular_edge(e, radius, center_x, center_y, tol)
                ]
                bottom_edges = [
                    e for e in bottom_edges
                    if self.is_circular_edge(e, radius, center_x, center_y, tol)
                ]

        return top_edges, bottom_edges

    def is_circular_edge(self, edge, radius, center_x, center_y, tol=1e-3):
        vertices = edge.GetVertices()
        if len(vertices) < 2:
            return False

        for v in vertices:
            dist = math.hypot(v.X - center_x, v.Y - center_y)
            if not math.isclose(dist, radius, abs_tol=tol * 2):
                return False
        return True

    def get_face_z_range(self, face):
        z_vals = []
        for edge in face.GetEdges():
            for v in edge.GetVertices():
                z_vals.append(v.Z)
        return (min(z_vals), max(z_vals)) if z_vals else (0.0, 0.0)


def create_sphere(work_part, diameter=100.0, center_x=0.0, center_y=0.0, center_z=0.0):
    sphere_builder = work_part.Features.CreateSphereBuilder(NXOpen.Features.Sphere.Null)

    try:
        sphere_builder.Diameter.SetFormula(str(diameter))
        point = work_part.Points.CreatePoint(NXOpen.Point3d(center_x, center_y, center_z))
        sphere_builder.CenterPoint = point
        return sphere_builder.Commit()
    finally:
        sphere_builder.Destroy()


def subtract_bodies(work_part, target_body, tool_body, tolerance=0.001):
    try:
        boolean_builder = work_part.Features.CreateBooleanBuilderUsingCollector(
            NXOpen.Features.BooleanFeature.Null
        )

        boolean_builder.Operation = NXOpen.Features.Feature.BooleanType.Subtract
        boolean_builder.Tolerance = tolerance

        rule_options = work_part.ScRuleFactory.CreateRuleOptions()
        rule_options.SetSelectedFromInactive(False)

        target_collector = work_part.ScCollectors.CreateCollector()
        target_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
            [target_body], True, rule_options
        )
        target_collector.ReplaceRules([target_rule], False)
        boolean_builder.TargetBodyCollector = target_collector

        tool_collector = work_part.ScCollectors.CreateCollector()
        tool_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
            [tool_body], True, rule_options
        )
        tool_collector.ReplaceRules([tool_rule], False)
        boolean_builder.ToolBodyCollector = tool_collector

        boolean_feature = boolean_builder.Commit()
        boolean_builder.Destroy()

        target_collector.Destroy()
        tool_collector.Destroy()
        rule_options.Dispose()

        return boolean_feature

    except Exception:
        return None


def unite_bodies(work_part, target_body, tool_body, tolerance=0.001):
    """
    合并两个体
    
    参数:
    - work_part: 工作部件
    - target_body: 目标体
    - tool_body: 要合并的工具体
    - tolerance: 公差
    
    返回:
    - 布尔特征对象
    """
    try:
        boolean_builder = work_part.Features.CreateBooleanBuilderUsingCollector(
            NXOpen.Features.BooleanFeature.Null
        )

        boolean_builder.Operation = NXOpen.Features.Feature.BooleanType.Unite
        boolean_builder.Tolerance = tolerance

        rule_options = work_part.ScRuleFactory.CreateRuleOptions()
        rule_options.SetSelectedFromInactive(False)

        target_collector = work_part.ScCollectors.CreateCollector()
        target_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
            [target_body], True, rule_options
        )
        target_collector.ReplaceRules([target_rule], False)
        boolean_builder.TargetBodyCollector = target_collector

        tool_collector = work_part.ScCollectors.CreateCollector()
        tool_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
            [tool_body], True, rule_options
        )
        tool_collector.ReplaceRules([tool_rule], False)
        boolean_builder.ToolBodyCollector = tool_collector

        boolean_feature = boolean_builder.Commit()
        boolean_builder.Destroy()

        target_collector.Destroy()
        tool_collector.Destroy()
        rule_options.Dispose()

        return boolean_feature

    except Exception:
        return None


def create_full_circle(work_part, center_xyz, radius):
    """创建完整圆"""
    center = NXOpen.Point3d(center_xyz[0], center_xyz[1], center_xyz[2])
    x_dir = NXOpen.Vector3d(1.0, 0.0, 0.0)
    y_dir = NXOpen.Vector3d(0.0, 1.0, 0.0)
    circle = work_part.Curves.CreateArc(
        center, x_dir, y_dir, radius, 0.0, 2.0 * math.pi
    )
    return circle


def create_section_from_curve(work_part, curve, distance_tol=0.001, 
                              angular_tol=0.001, chaining_tol=0.05):
    """将曲线转换为Section"""
    section = work_part.Sections.CreateSection(distance_tol, angular_tol, chaining_tol)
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


def create_conical_frustum_at_point(work_part, bottom_center_x, bottom_center_y, 
                                   bottom_center_z, bottom_r, top_r, z_offset=57.95,
                                   distance_tol=0.001, angular_tol=0.001, chaining_tol=0.05):
    """
    在指定位置创建圆台
    
    参数:
    - work_part: 工作部件
    - bottom_center_x: 底圆中心的X坐标
    - bottom_center_y: 底圆中心的Y坐标
    - bottom_center_z: 底圆中心的Z坐标
    - bottom_r: 底圆半径
    - top_r: 顶圆半径
    - z_offset: 顶圆相对于底圆的Z轴偏移量，默认57.95
    - distance_tol: 距离公差
    - angular_tol: 角度公差
    - chaining_tol: 链接公差

    返回:
    - 创建的圆台特征
    """
    try:
        # 创建底圆（第一个圆）- 使用指定的底面中心坐标
        bottom_center = (bottom_center_x, bottom_center_y, bottom_center_z)
        circle_bottom = create_full_circle(work_part, bottom_center, bottom_r)

        # 创建顶圆（第二个圆），XY坐标相同，Z坐标增加z_offset
        top_center = (bottom_center_x, bottom_center_y, bottom_center_z + z_offset)
        circle_top = create_full_circle(work_part, top_center, top_r)

        circles = [circle_bottom, circle_top]

        # 转换为Section
        sec_bottom = create_section_from_curve(work_part, circle_bottom, 
                                              distance_tol, angular_tol, chaining_tol)
        sec_top = create_section_from_curve(work_part, circle_top, 
                                           distance_tol, angular_tol, chaining_tol)

        # Loft放样
        frustum = loft_two_sections(work_part, sec_bottom, sec_top)

        # 隐藏圆曲线
        hide_curves(circles)

        return frustum

    except Exception as e:
        print(f"创建圆台时出错: {str(e)}")
        raise


def create_complete_assembly(config=None):
    """
    创建完整的装配模型
    
    参数:
    - config: 配置字典，包含所有几何参数
    """
    if config is None:
        config = get_default_config()
    
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    
    print("=" * 50)
    print("开始创建装配模型")
    print("=" * 50)
    
    # 获取配置参数
    first_cylinder = config["first_cylinder"]
    sphere = config["sphere"]
    second_cylinder = config["second_cylinder"]
    frustum = config["frustum"]
    tolerances = config["tolerances"]
    
    # 创建倒角工具
    chamfer_tool = ChamferTool(work_part)
    
    # 1. 创建第一个圆柱体
    print("1. 创建第一个圆柱体...")
    cylinder_builder = work_part.Features.CreateCylinderBuilder(
        NXOpen.Features.Feature.Null
    )
    try:
        pos = first_cylinder["position"]
        dir_vec = first_cylinder["direction"]
        cylinder_builder.Origin = NXOpen.Point3d(pos[0], pos[1], pos[2])
        cylinder_builder.Direction = NXOpen.Vector3d(dir_vec[0], dir_vec[1], dir_vec[2])
        cylinder_builder.Diameter.RightHandSide = str(first_cylinder["diameter"])
        cylinder_builder.Height.RightHandSide = str(first_cylinder["height"])
        cylinder_builder.BooleanOption.Type = (
            NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
        )
        cylinder_feature = cylinder_builder.Commit()
        print(f"第一个圆柱体创建成功")
    finally:
        cylinder_builder.Destroy()

    cylinder_body = cylinder_feature.GetBodies()[0]
    print(f"第一个圆柱体: {cylinder_body}")

    # 2. 对第一个圆柱体进行倒角
    print("2. 对第一个圆柱体进行倒角...")
    radius = first_cylinder["diameter"] / 2.0
    top_edges, bottom_edges = chamfer_tool.find_cylinder_top_bottom_edges(
        cylinder_body, radius, pos[0], pos[1], tol=tolerances["selection"]
    )

    if top_edges:
        chamfer_tool.chamfer_edges(top_edges, 
                                  first_cylinder["chamfer_distance"], 
                                  first_cylinder["chamfer_angle"])
        print("倒角完成")
    else:
        print("未找到需要倒角的边")

    # 3. 创建球体并执行布尔减
    print("3. 创建球体并执行布尔减...")
    sphere_center_z = pos[2] + sphere["center_offset_z"]
    sphere_feature = create_sphere(
        work_part,
        diameter=sphere["diameter"],
        center_x=pos[0],
        center_y=pos[1],
        center_z=sphere_center_z
    )
    sphere_body = sphere_feature.GetBodies()[0]
    print(f"球体: {sphere_body}")

    print("3.1 从第一个圆柱体中减去球体...")
    subtract_feature1 = subtract_bodies(work_part, cylinder_body, sphere_body, 
                                      tolerance=tolerances["boolean"])
    if subtract_feature1:
        print("圆柱体减去球体成功")
        # 获取更新后的圆柱体
        updated_bodies = subtract_feature1.GetBodies()
        if updated_bodies and len(updated_bodies) > 0:
            cylinder_body = updated_bodies[0]
            print(f"更新后的圆柱体: {cylinder_body}")
    else:
        print("圆柱体减去球体失败")

    # 4. 创建第二个圆柱体
    print("4. 创建第二个圆柱体...")
    second_cylinder_builder = work_part.Features.CreateCylinderBuilder(
        NXOpen.Features.Feature.Null
    )
    try:
        # 第二个圆柱体的起始点：在第一个圆柱体的底面中心
        second_cylinder_builder.Origin = NXOpen.Point3d(pos[0], pos[1], pos[2])
        
        # 方向配置
        dir_vec = second_cylinder["direction"]
        second_cylinder_builder.Direction = NXOpen.Vector3d(dir_vec[0], dir_vec[1], dir_vec[2])
        
        # 直径和高度
        second_cylinder_builder.Diameter.RightHandSide = str(second_cylinder["diameter"])
        second_cylinder_builder.Height.RightHandSide = str(second_cylinder["height"])
        
        second_cylinder_builder.BooleanOption.Type = (
            NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
        )
        second_cylinder_feature = second_cylinder_builder.Commit()
        print("第二个圆柱体创建成功")
    finally:
        second_cylinder_builder.Destroy()
    
    second_cylinder_body = second_cylinder_feature.GetBodies()[0]
    print(f"第二个圆柱体: {second_cylinder_body}")
    
    # 5. 合并两个圆柱体
    print("5. 合并两个圆柱体...")
    unite_feature = unite_bodies(work_part, cylinder_body, second_cylinder_body,
                                tolerance=tolerances["boolean"])
    
    combined_body = None
    if unite_feature:
        print("合并成功")
        # 获取合并后的体
        combined_bodies = unite_feature.GetBodies()
        if combined_bodies and len(combined_bodies) > 0:
            combined_body = combined_bodies[0]
            print(f"合并后的组合体: {combined_body}")
    else:
        print("合并失败")
        combined_body = cylinder_body  # 如果合并失败，使用第一个圆柱体
    
    # 6. 创建圆台（位于第二个圆柱体底面中心）
    print("6. 创建圆台...")
    # 计算第二个圆柱体的底面中心坐标
    # 如果方向向下，则底面在负方向
    second_cylinder_bottom_z = pos[2]
    if dir_vec[2] < 0:  # 向下方向
        second_cylinder_bottom_z -= second_cylinder["height"]
    elif dir_vec[2] > 0:  # 向上方向
        second_cylinder_bottom_z = pos[2]
    
    print(f"圆台底面中心Z坐标: {second_cylinder_bottom_z}")
    
    # 获取截面公差
    section_tol = tolerances["section"]
    distance_tol, angular_tol, chaining_tol = section_tol
    
    frustum_feature = create_conical_frustum_at_point(
        work_part,
        bottom_center_x=pos[0],
        bottom_center_y=pos[1],
        bottom_center_z=second_cylinder_bottom_z,
        bottom_r=frustum["bottom_radius"],
        top_r=frustum["top_radius"],
        z_offset=frustum["height"],
        distance_tol=distance_tol,
        angular_tol=angular_tol,
        chaining_tol=chaining_tol
    )
    
    if frustum_feature:
        frustum_body = frustum_feature.GetBodies()[0]
        print(f"圆台体: {frustum_body}")
    else:
        print("圆台创建失败")
        frustum_body = None
    
    # 7. 执行布尔减运算：从合并的圆柱体中减去圆台
    print("7. 执行布尔减运算：从合并的圆柱体中减去圆台...")
    if combined_body and frustum_body:
        print(f"目标体(两个圆柱体): {combined_body}")
        print(f"工具体(圆台): {frustum_body}")
        
        final_subtract_feature = subtract_bodies(work_part, combined_body, frustum_body, 
                                              tolerance=tolerances["boolean"])
        
        if final_subtract_feature:
            print("最终布尔减运算成功！")
        else:
            print("最终布尔减运算失败")
    else:
        print("无法执行布尔减：缺少目标体或工具体")
        final_subtract_feature = None
    
    work_part.ModelingViews.WorkView.Fit()
    
    print("=" * 50)
    print("模型创建完成！")
    print("=" * 50)
    
    return cylinder_feature, sphere_feature, subtract_feature1, second_cylinder_feature, frustum_feature, final_subtract_feature


def get_default_config():      #改参数
    """获取默认配置"""
    return {
        # 第一个圆柱体
        "first_cylinder": {
            "diameter": 30.0,
            "height": 15.0,
            "position": (0.0, 0.0, -50.0),
            "direction": (0.0, 0.0, 1.0),
            "chamfer_distance": 1.0,
            "chamfer_angle": 45.0
        },
        
        # 球体
        "sphere": {
            "diameter": 32.0,
            "center_offset_z": 27.95
        },
        
        # 第二个圆柱体
        "second_cylinder": {
            "diameter": 12.0,
            "height": 46.0,
            "direction": (0.0, 0.0, -1.0)
        },
        
        # 圆台
        "frustum": {
            "bottom_radius": 2.7624,
            "top_radius": 1.7483,
            "height": 59
        },
        
        # 公差
        "tolerances": {
            "chamfer": 0.001,
            "boolean": 0.001,
            "selection": 0.01,
            "section": (0.001, 0.001, 0.05)
        }
    }


# 运行主函数
if __name__ == "__main__":

    cylinder, sphere, subtract1, second_cylinder, frustum, final_result = create_complete_assembly()
