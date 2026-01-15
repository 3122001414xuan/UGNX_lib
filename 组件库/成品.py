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


def create_boolean_subtract(target_body, tool_body):
    """
    执行布尔减运算：target_body - tool_body
    
    参考成功案例代码，使用CreateBooleanBuilderUsingCollector
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    
    print(f"执行布尔减运算：目标体 - 工具体")
    print(f"目标体类型: {type(target_body)}, 工具体类型: {type(tool_body)}")
    
    try:
        # 创建布尔运算构建器
        boolean_builder = work_part.Features.CreateBooleanBuilderUsingCollector(
            NXOpen.Features.BooleanFeature.Null
        )
        
        # 设置布尔运算类型为减
        boolean_builder.Operation = NXOpen.Features.Feature.BooleanType.Subtract
        boolean_builder.Tolerance = 0.001

        # 创建规则选项
        rule_options = work_part.ScRuleFactory.CreateRuleOptions()
        rule_options.SetSelectedFromInactive(False)

        # 目标体 Collector
        target_collector = work_part.ScCollectors.CreateCollector()
        target_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
            [target_body], True, rule_options
        )
        target_collector.ReplaceRules([target_rule], False)
        boolean_builder.TargetBodyCollector = target_collector

        # 工具体 Collector
        tool_collector = work_part.ScCollectors.CreateCollector()
        tool_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
            [tool_body], True, rule_options
        )
        tool_collector.ReplaceRules([tool_rule], False)
        boolean_builder.ToolBodyCollector = tool_collector

        # 执行布尔运算
        print("正在执行布尔减运算...")
        boolean_feature = boolean_builder.Commit()
        boolean_builder.Destroy()
        
        if boolean_feature:
            print("布尔减运算成功完成")
            return boolean_feature
        else:
            print("布尔减运算失败，返回None")
            return None
            
    except Exception as ex:
        print(f"布尔减运算失败: {str(ex)}")
        return None


def create_stacked_cylinders_with_chamfers(
        origin_x=0.0, origin_y=0.0,
        base_z=0.0,  # 最底层圆柱体的起始Z坐标
        radius1=50.0, height1=15.0,  # 圆柱体1：最底层
        radius2=40.0, height2=15.0,  # 圆柱体2：中间层
        radius3=30.0, height3=15.0,  # 圆柱体3：最顶层
        chamfer_distance=1.0,
        chamfer_angle=45.0
):
    """创建三个堆叠的圆柱体"""
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    chamfer_tool = ChamferTool(work_part)

    # 计算三个圆柱体的起始Z坐标
    z1 = base_z  # 圆柱体1在最底层
    z2 = base_z + height1  # 圆柱体2在圆柱体1上面
    z3 = base_z + height1 + height2  # 圆柱体3在圆柱体2上面

    print("圆柱体堆叠顺序（从下到上）：")
    print(f"圆柱体1: 半径={radius1}, 高度={height1}, 起始Z={z1:.2f}, 结束Z={z1+height1:.2f}")
    print(f"圆柱体2: 半径={radius2}, 高度={height2}, 起始Z={z2:.2f}, 结束Z={z2+height2:.2f}")
    print(f"圆柱体3: 半径={radius3}, 高度={height3}, 起始Z={z3:.2f}, 结束Z={z3+height3:.2f}")

    # 创建圆柱体1（最底层）
    cylinder1_builder = work_part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
    cylinder1_builder.Origin = NXOpen.Point3d(origin_x, origin_y, z1)
    cylinder1_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
    cylinder1_builder.Diameter.RightHandSide = str(radius1 * 2)
    cylinder1_builder.Height.RightHandSide = str(height1)
    cylinder1_builder.BooleanOption.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    cylinder1_feature = cylinder1_builder.Commit()
    cylinder1_builder.Destroy()
    cylinder1_body = cylinder1_feature.GetBodies()[0]

    # 为圆柱体1（最底层）添加顶部和底部倒角
    print("\n为圆柱体1（最底层）添加顶部和底部倒角...")
    top_edges1, bottom_edges1 = chamfer_tool.find_cylinder_top_bottom_edges(
        cylinder1_body, radius1, origin_x, origin_y, tol=0.01
    )

    # 添加底部倒角
    if bottom_edges1:
        print(f"  添加底部倒角，边数: {len(bottom_edges1)}")
        chamfer_tool.chamfer_edges(bottom_edges1, chamfer_distance, chamfer_angle)
    else:
        print("  警告：未找到底部边缘")

    # 添加顶部倒角
    if top_edges1:
        print(f"  添加顶部倒角，边数: {len(top_edges1)}")
        chamfer_tool.chamfer_edges(top_edges1, chamfer_distance, chamfer_angle)
    else:
        print("  警告：未找到顶部边缘")

    # 创建圆柱体2（中间层）
    cylinder2_builder = work_part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
    cylinder2_builder.Origin = NXOpen.Point3d(origin_x, origin_y, z2)
    cylinder2_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
    cylinder2_builder.Diameter.RightHandSide = str(radius2 * 2)
    cylinder2_builder.Height.RightHandSide = str(height2)
    cylinder2_builder.BooleanOption.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    cylinder2_feature = cylinder2_builder.Commit()
    cylinder2_builder.Destroy()
    cylinder2_body = cylinder2_feature.GetBodies()[0]

    # 创建圆柱体3（最顶层）
    cylinder3_builder = work_part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
    cylinder3_builder.Origin = NXOpen.Point3d(origin_x, origin_y, z3)
    cylinder3_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
    cylinder3_builder.Diameter.RightHandSide = str(radius3 * 2)
    cylinder3_builder.Height.RightHandSide = str(height3)
    cylinder3_builder.BooleanOption.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    cylinder3_feature = cylinder3_builder.Commit()
    cylinder3_builder.Destroy()
    cylinder3_body = cylinder3_feature.GetBodies()[0]

    # 将三个圆柱体合并为一个实体（使用布尔并运算）
    print("\n将三个圆柱体合并为一个实体...")
    
    # 先合并圆柱体1和圆柱体2
    combined_body = create_boolean_unite(cylinder1_body, cylinder2_body)
    
    # 再合并结果和圆柱体3
    if combined_body:
        final_body = create_boolean_unite(combined_body, cylinder3_body)
    else:
        print("警告：合并失败，使用圆柱体3作为最终主体")
        final_body = cylinder3_body

    print("\n三个圆柱体堆叠创建完成！")
    print("注意：最底层圆柱体有顶部和底部倒角")

    # 显示总高度
    total_height = height1 + height2 + height3
    print(f"圆柱体总高度: {total_height:.2f} mm")

    # 返回相关信息，供管道创建使用
    return {
        'origin_x': origin_x,
        'origin_y': origin_y,
        'base_z': base_z,  # 最底层圆柱体起始Z坐标
        'cylinder_top_z': z3 + height3,  # 圆柱体顶部Z坐标
        'total_height': total_height,
        'cylinder3_body': cylinder3_body,  # 最顶层圆柱体主体
        'final_body': final_body  # 合并后的主体
    }


def create_boolean_unite(target_body, tool_body):
    """
    执行布尔并运算：target_body + tool_body
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    
    try:
        # 创建布尔运算构建器
        boolean_builder = work_part.Features.CreateBooleanBuilderUsingCollector(
            NXOpen.Features.BooleanFeature.Null
        )
        
        # 设置布尔运算类型为并
        boolean_builder.Operation = NXOpen.Features.Feature.BooleanType.Unite
        boolean_builder.Tolerance = 0.001

        # 创建规则选项
        rule_options = work_part.ScRuleFactory.CreateRuleOptions()
        rule_options.SetSelectedFromInactive(False)

        # 目标体 Collector
        target_collector = work_part.ScCollectors.CreateCollector()
        target_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
            [target_body], True, rule_options
        )
        target_collector.ReplaceRules([target_rule], False)
        boolean_builder.TargetBodyCollector = target_collector

        # 工具体 Collector
        tool_collector = work_part.ScCollectors.CreateCollector()
        tool_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
            [tool_body], True, rule_options
        )
        tool_collector.ReplaceRules([tool_rule], False)
        boolean_builder.ToolBodyCollector = tool_collector

        # 执行布尔运算
        boolean_feature = boolean_builder.Commit()
        boolean_builder.Destroy()
        
        # 获取合并后的主体
        if boolean_feature:
            # 布尔并运算后，目标体被修改，返回目标体
            return target_body
        else:
            return None
            
    except Exception as ex:
        print(f"布尔并运算失败: {str(ex)}")
        return None


def create_pipe_on_cylinder(
        cylinder_origin_x=0.0,
        cylinder_origin_y=0.0,
        cylinder_base_z=0.0,  # 最底层圆柱体的起始Z坐标
        z_offset=92.3,  # 管道相对于圆柱体底部起始点的偏移量
        circle_radius=14.2,
        tube_outer_diameter=4.0,
        tube_inner_diameter=0.0,
        hidden_layer=256
):
    """在圆柱体上方创建圆形管道"""
    the_session = NXOpen.Session.GetSession()
    work_part = the_session.Parts.Work

    print("\n" + "=" * 50)
    print("开始创建管道...")

    # 计算管道的起始点坐标
    pipe_start_z = cylinder_base_z + z_offset
    print(f"圆柱体底部起始点: ({cylinder_origin_x}, {cylinder_origin_y}, {cylinder_base_z})")
    print(f"管道起始点: ({cylinder_origin_x}, {cylinder_origin_y}, {pipe_start_z:.2f})")
    print(f"Z轴偏移量: {z_offset} mm")

    # 1. 创建圆
    the_session.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "创建圆")

    # 使用与圆柱体相同的原点坐标创建圆心点
    center = NXOpen.Point3d(
        cylinder_origin_x,
        cylinder_origin_y,
        pipe_start_z
    )
    normal = NXOpen.Vector3d(0.0, 1.0, 0.0)
    start_direction = NXOpen.Vector3d(1.0, 0.0, 0.0)

    circle = work_part.Curves.CreateArc(
        center, normal, start_direction,
        circle_radius, 0.0, 2 * math.pi
    )
    print(f"圆形扫描路径创建成功，半径: {circle_radius}mm")
    print(f"圆心位置: ({cylinder_origin_x}, {cylinder_origin_y}, {pipe_start_z:.2f})")

    # 2. 立即隐藏圆
    try:
        circle.SetVisibility(NXOpen.SmartObject.VisibilityOption.Hidden)
        print("圆形扫描路径已立即隐藏")
    except:
        pass

    # 3. 创建管道
    the_session.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "创建管道")

    tubeBuilder = work_part.Features.CreateTubeBuilder(NXOpen.Features.Feature.Null)
    tubeBuilder.OuterDiameter.SetFormula(str(tube_outer_diameter))
    tubeBuilder.InnerDiameter.SetFormula(str(tube_inner_diameter))
    tubeBuilder.Tolerance = 0.001

    # 布尔操作设置 - 设置为创建独立实体
    targetBodies = [NXOpen.Body.Null]
    tubeBuilder.BooleanOption.SetTargetBodies(targetBodies)
    tubeBuilder.BooleanOption.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create

    # 路径截面设置
    tubeBuilder.PathSection.DistanceTolerance = 0.001
    tubeBuilder.PathSection.ChainingTolerance = 0.00095
    tubeBuilder.PathSection.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyCurves)

    # 选择圆作为路径
    curveDumbRule = work_part.ScRuleFactory.CreateRuleCurveDumb([circle])

    # 使用圆心坐标创建选择点（确保在圆附近）
    selection_point = NXOpen.Point3d(
        cylinder_origin_x,
        cylinder_origin_y + circle_radius,  # 在圆的正Y方向
        pipe_start_z
    )

    tubeBuilder.PathSection.AddToSection(
        [curveDumbRule], circle, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
        selection_point, NXOpen.Section.Mode.Create, False
    )

    # 提交创建管道
    tubeFeature = tubeBuilder.Commit()
    the_session.UpdateManager.DoUpdate(0)

    pipe_body = None
    if tubeFeature is not None:
        # 获取管道的主体
        pipe_bodies = tubeFeature.GetBodies()
        if pipe_bodies and len(pipe_bodies) > 0:
            pipe_body = pipe_bodies[0]
        
        print("管道创建成功")
        print(f"管道外径: {tube_outer_diameter}mm, 内径: {tube_inner_diameter}mm")
    else:
        print("管道创建失败！")

    tubeBuilder.Destroy()

    # 4. 移动圆到隐藏图层
    if circle is not None:
        try:
            work_part.Layers.MoveObjects(hidden_layer, [circle], False)
            print(f"圆形扫描路径已移动到图层 {hidden_layer}")

            # 设置图层为隐藏状态
            work_part.Layers.SetState(hidden_layer, NXOpen.Layer.State.Hidden)
            print("图层已设置为隐藏状态")

        except Exception as e:
            print(f"图层操作失败: {e}")
            # 备用隐藏方案
            try:
                circle.SetVisibility(NXOpen.SmartObject.VisibilityOption.Hidden)
            except:
                pass

    # 5. 最终隐藏确认
    if circle is not None:
        try:
            the_session.DisplayManager.BlankObjects([circle])
        except:
            pass

    print("管道创建完成！")
    print("=" * 50)
    
    return pipe_body


def main():
    """主函数：创建圆柱体和管道，并执行布尔运算"""

    # 圆柱体参数
    cylinder_params = {
        'origin_x': 0.0,
        'origin_y': 0.0,
        'base_z': 0.0,  # 最底层圆柱体从Z=0开始
        'radius1': 15.0,
        'height1': 8.0,  # 最底层
        'radius2': 12.5,
        'height2': 41.0,  # 中间层
        'radius3': 12.4985,
        'height3': 92.24,  # 最顶层
        'chamfer_distance': 1.0,
        'chamfer_angle': 45.0
    }

    # 管道参数
    pipe_params = {
        'circle_radius': 14.2,  # 圆形扫描路径的半径
        'tube_outer_diameter': 4.0,  # 管道外径
        'tube_inner_diameter': 0.0,  # 管道内径（0=实心）
        'z_offset': 92.3,  # 管道相对于圆柱体底部起始点的Z轴偏移量
        'hidden_layer': 256  # 隐藏图层
    }

    print("开始创建三维模型...")
    print("=" * 50)

    # 步骤1：创建堆叠的圆柱体
    print("\n步骤1: 创建堆叠的圆柱体")
    print("-" * 30)
    cylinder_info = create_stacked_cylinders_with_chamfers(**cylinder_params)

    print("\n" + "=" * 50)

    # 步骤2：在圆柱体上方创建管道
    print("\n步骤2: 在圆柱体上方创建圆形管道")
    print("-" * 30)
    
    pipe_body = create_pipe_on_cylinder(
        cylinder_origin_x=cylinder_info['origin_x'],
        cylinder_origin_y=cylinder_info['origin_y'],
        cylinder_base_z=cylinder_info['base_z'],  # 使用最底层圆柱体的起始Z坐标
        **pipe_params
    )

    # 步骤3：执行布尔减运算 - 使用最顶层圆柱体减去管道
    print("\n步骤3: 执行布尔减运算")
    print("-" * 30)
    
    if pipe_body is not None:
        # 这里可以选择使用最顶层圆柱体(cylinder3_body)或合并后的主体(final_body)
        # 使用最顶层圆柱体进行布尔减运算
        target_body = cylinder_info['cylinder3_body']
        
        print("执行布尔减运算：最顶层圆柱体 - 管道")
        boolean_result = create_boolean_subtract(target_body, pipe_body)
        
        if boolean_result:
            print("✓ 布尔减运算成功完成！")
            print("  管道已从最顶层圆柱体中减去")
        else:
            print("✗ 布尔减运算失败")
            
            # 尝试备用方案：使用合并后的主体
            print("尝试备用方案：使用合并后的主体...")
            if cylinder_info.get('final_body'):
                boolean_result = create_boolean_subtract(cylinder_info['final_body'], pipe_body)
                if boolean_result:
                    print("✓ 备用方案布尔减运算成功完成！")
                else:
                    print("✗ 备用方案也失败")
    else:
        print("管道创建失败，无法执行布尔运算")

    # 总结信息
    print("\n" + "=" * 50)
    print("模型创建完成！")
    print(f"圆柱体底部起始点Z坐标: {cylinder_info['base_z']} mm")
    print(f"圆柱体顶部Z坐标: {cylinder_info['cylinder_top_z']:.2f} mm")
    print(f"圆柱体总高度: {cylinder_info['total_height']:.2f} mm")
    print(f"管道起始Z坐标: {cylinder_info['base_z'] + pipe_params['z_offset']:.2f} mm")
    print(f"管道与圆柱体底部相对高度差: {pipe_params['z_offset']} mm")
    
    # 计算管道与圆柱体顶部的实际距离
    pipe_to_top_distance = (cylinder_info['base_z'] + pipe_params['z_offset']) - cylinder_info['cylinder_top_z']
    print(f"管道与圆柱体顶部的距离: {pipe_to_top_distance:.2f} mm")
    
    print("=" * 50)

    # 更新视图
    the_session = NXOpen.Session.GetSession()
    work_part = the_session.Parts.Work
    work_part.ModelingViews.WorkView.Fit()


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"执行错误: {e}")