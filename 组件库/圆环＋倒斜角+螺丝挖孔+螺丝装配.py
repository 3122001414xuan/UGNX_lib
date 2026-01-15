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

    def find_cylinder_top_bottom_edges(self, body, outer_radius, inner_radius, center_x, center_y, tol=1e-3):
        """查找圆柱体顶部和底部的圆形边"""
        top_outer_edges = []
        bottom_outer_edges = []
        top_inner_edges = []
        bottom_inner_edges = []

        all_edges = []
        for face in body.GetFaces():
            all_edges.extend(face.GetEdges())

        if not all_edges:
            return top_outer_edges, bottom_outer_edges, top_inner_edges, bottom_inner_edges

        # 收集所有顶点并找到Z范围
        all_vertices = []
        for edge in all_edges:
            all_vertices.extend(edge.GetVertices())

        z_vals = [v.Z for v in all_vertices]
        min_z, max_z = min(z_vals), max(z_vals)

        # 分类边缘
        for edge in all_edges:
            vertices = edge.GetVertices()
            if len(vertices) < 2:
                continue

            # 检查所有顶点是否在同一个Z平面
            z_values = [v.Z for v in vertices]
            if not all(math.isclose(z, z_values[0], abs_tol=tol) for z in z_values):
                continue

            z_val = z_values[0]

            # 检查是否为圆形（检查第一个顶点）
            v = vertices[0]
            dist = math.hypot(v.X - center_x, v.Y - center_y)

            if math.isclose(dist, outer_radius, abs_tol=tol * 2):
                # 外圆边
                if math.isclose(z_val, max_z, abs_tol=tol):
                    top_outer_edges.append(edge)
                elif math.isclose(z_val, min_z, abs_tol=tol):
                    bottom_outer_edges.append(edge)

            elif math.isclose(dist, inner_radius, abs_tol=tol * 2):
                # 内圆边
                if math.isclose(z_val, max_z, abs_tol=tol):
                    top_inner_edges.append(edge)
                elif math.isclose(z_val, min_z, abs_tol=tol):
                    bottom_inner_edges.append(edge)

        return top_outer_edges, bottom_outer_edges, top_inner_edges, bottom_inner_edges


class EdgeBlendTool:
    """EdgeBlendTool 工具类，用于对边进行圆角处理"""

    def __init__(self, work_part):
        self.work_part = work_part

    def blend_edges(self, edges, radius):
        """核心倒角方法：对指定的边进行圆角处理"""
        if not edges:
            return None

        # 创建倒角构建器
        builder = self.work_part.Features.CreateEdgeBlendBuilder(NXOpen.Features.Feature.Null)
        try:
            # 创建边收集器
            collector = self.work_part.ScCollectors.CreateCollector()
            rules = []

            for edge in edges:
                opt = self.work_part.ScRuleFactory.CreateRuleOptions()
                # 创建边选择规则
                rule = self.work_part.ScRuleFactory.CreateRuleEdgeDumb([edge], opt)
                rules.append(rule)
                opt.Dispose()

            # 将规则应用到收集器
            collector.ReplaceRules(rules, False)
            collector.AddEvaluationFilter(NXOpen.ScEvaluationFiltertype.LaminarEdge)

            # 添加边集合并设置圆角半径
            builder.AddChainset(collector, str(radius))

            # 提交特征创建
            return builder.CommitFeature()
        finally:
            builder.Destroy()

    def find_edges_of_face_z(self, face, z_value, tol=1e-3):
        """查找面上指定Z坐标的边"""
        edges = []
        for edge in face.GetEdges():
            point1, point2 = edge.GetVertices()
            z1 = point1.Z
            z2 = point2.Z
            # 如果边的任一顶点在指定Z坐标附近
            if math.isclose(z1, z_value, abs_tol=tol) or math.isclose(z2, z_value, abs_tol=tol):
                edges.append(edge)
        return edges

    def find_body_edges_at_z(self, body, z_value, tol=1e-3):
        """查找实体上指定Z坐标的所有边"""
        edges = []
        for face in body.GetFaces():
            edges.extend(self.find_edges_of_face_z(face, z_value, tol))
        return edges

    def find_outer_edges_at_top(self, body, radius, height, center_x=0, center_y=0, tol=1e-3):
        """查找圆柱体顶部的外边缘（圆形边缘）"""
        edges = []
        top_z = height  # 圆柱体顶部Z坐标

        for face in body.GetFaces():
            # 检查这个面是否是圆柱体的侧面
            if hasattr(face, 'GeometryType'):
                if face.GeometryType == NXOpen.Face.GeometryTypes.Cylinder:
                    # 获取圆柱面
                    surface = face.GetSurface()
                    if surface.SurfaceType == NXOpen.Surface.SurfaceTypes.Cylinder:
                        cylinder = surface
                        axis_point = cylinder.AxisPoint
                        axis_dir = cylinder.AxisDirection

                        # 检查是否是垂直圆柱体
                        if math.isclose(axis_dir.X, 0, abs_tol=tol) and math.isclose(axis_dir.Y, 0, abs_tol=tol):
                            # 检查面的顶部边缘
                            for edge in face.GetEdges():
                                # 获取边的顶点
                                vertices = edge.GetVertices()
                                if len(vertices) >= 2:
                                    v1 = vertices[0]
                                    v2 = vertices[1]

                                    # 检查顶点是否在顶部
                                    if (math.isclose(v1.Z, top_z, abs_tol=tol) and
                                            math.isclose(v2.Z, top_z, abs_tol=tol)):
                                        # 检查顶点是否在圆周上（距离中心点等于半径）
                                        dist1 = math.sqrt((v1.X - center_x) ** 2 + (v1.Y - center_y) ** 2)
                                        dist2 = math.sqrt((v2.X - center_x) ** 2 + (v2.Y - center_y) ** 2)

                                        if (math.isclose(dist1, radius, abs_tol=tol) and
                                                math.isclose(dist2, radius, abs_tol=tol)):
                                            edges.append(edge)

        # 如果没找到，尝试用Z坐标查找
        if not edges:
            print("使用Z坐标方法查找顶部边缘...")
            edges = self.find_body_edges_at_z(body, top_z, tol)

            # 过滤出外边缘（距离中心点接近半径的边）
            outer_edges = []
            for edge in edges:
                vertices = edge.GetVertices()
                if len(vertices) >= 2:
                    v1 = vertices[0]
                    dist = math.sqrt((v1.X - center_x) ** 2 + (v1.Y - center_y) ** 2)
                    if math.isclose(dist, radius, abs_tol=tol * 2):  # 放宽容差
                        outer_edges.append(edge)

            return outer_edges

        return edges


class ScrewCreator:
    def __init__(self):
        self.theSession = NXOpen.Session.GetSession()
        self.theUI = NXOpen.UI.GetUI()

    def create_cylinder1(self, work_part, x=0.0, y=0.0, start_z=0.0, length=80.0, diameter=30.0):
        """创建螺杆圆柱体（完全参数化位置）"""
        cyl1_builder = work_part.Features.CreateCylinderBuilder(None)
        cyl1_builder.Origin = NXOpen.Point3d(x, y, start_z)  # 使用参数化的XYZ坐标
        cyl1_builder.Diameter.RightHandSide = str(diameter)
        cyl1_builder.Height.RightHandSide = str(length)
        cyl1_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)

        feat = cyl1_builder.CommitFeature()
        body = feat.GetBodies()[0]
        cyl1_builder.Destroy()
        return body

    def create_hex_prism(self, workPart, center_x=0.0, center_y=0.0, start_z=0.0, across_flats_distance=50.0,
                         height=60.0):
        """创建六棱柱用于挖空（中心点参数化）"""
        circumradius = across_flats_distance / math.sqrt(3)

        # 创建六边形轮廓（以center_x, center_y为中心）
        pts = []
        for i in range(6):
            ang = math.radians(60.0 * i)
            pts.append(NXOpen.Point3d(
                float(center_x + circumradius * math.cos(ang)),
                float(center_y + circumradius * math.sin(ang)),
                start_z))

        lines = []
        for i in range(6):
            p1 = pts[i]
            p2 = pts[(i + 1) % 6]
            lines.append(workPart.Curves.CreateLine(p1, p2))

        extrudeBuilder = workPart.Features.CreateExtrudeBuilder(NXOpen.Features.Feature.Null)
        section = workPart.Sections.CreateSection(0.001, 0.001, 0.05)
        extrudeBuilder.Section = section

        for ln in lines:
            ruleOpt = workPart.ScRuleFactory.CreateRuleOptions()
            rule = workPart.ScRuleFactory.CreateRuleBaseCurveDumb([ln], ruleOpt)
            section.AddToSection([rule], None, None, None,
                                 NXOpen.Point3d(0.0, 0.0, 0.0),
                                 NXOpen.Section.Mode.Create, False)
            ruleOpt.Dispose()

        extrudeBuilder.Direction = workPart.Directions.CreateDirection(
            NXOpen.Point3d(0.0, 0.0, 0.0),
            NXOpen.Vector3d(0.0, 0.0, -1.0),
            NXOpen.SmartObject.UpdateOption.WithinModeling
        )
        extrudeBuilder.Limits.StartExtend.Value.SetFormula("0")
        extrudeBuilder.Limits.EndExtend.Value.SetFormula(str(height))

        feat = extrudeBuilder.CommitFeature()
        body = feat.GetBodies()[0]
        extrudeBuilder.Destroy()

        for ln in lines:
            ln.Blank()

        return body

    def create_cylinder(self, workPart, x=0.0, y=0.0, start_z=0.0, radius=27.0, height=36.0):
        """创建螺母圆柱体（完全参数化位置）"""
        cyl_builder = workPart.Features.CreateCylinderBuilder(None)
        cyl_builder.Origin = NXOpen.Point3d(x, y, start_z)  # 使用参数化的XYZ坐标
        cyl_builder.Diameter.RightHandSide = str(radius * 2)
        cyl_builder.Height.RightHandSide = str(height)
        cyl_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
        feat = cyl_builder.CommitFeature()
        body = feat.GetBodies()[0]
        cyl_builder.Destroy()
        return body

    def create_screw_model(self,
                           screw_length=80.0,
                           base_x=0.0, base_y=0.0, base_z=0.0,
                           screw_diameter=25.0,
                           nut_radius=27.0, nut_height=36.0,
                           hex_width=27.0, hex_height=15.0):
        """创建完整的螺丝钉结构（所有参数完全参数化）"""
        workPart = self.theSession.Parts.Work
        blend_tool = EdgeBlendTool(workPart)

        try:
            # 基准点完全参数化
            print(f"基准点坐标: X={base_x}, Y={base_y}, Z={base_z}")

            # 计算各部件的位置（相对于基准点）
            # 螺母从基准点开始
            nut_start_z = base_z

            # 螺杆在螺母下方（负Z方向）
            screw_start_z = base_z - screw_length

            # 六棱柱在螺母上方
            hex_start_z = base_z + nut_height

            # 1) 创建螺母圆柱体（以基准点开始）
            print(f"创建螺母圆柱体（位置: X={base_x}, Y={base_y}, Z={nut_start_z}）...")
            nut_body = self.create_cylinder(workPart,
                                            x=base_x,
                                            y=base_y,
                                            start_z=nut_start_z,
                                            radius=nut_radius,
                                            height=nut_height)

            # 对螺母圆柱体顶部外边缘进行倒角（挖孔前）
            print("对螺母圆柱体顶部外边缘进行倒角（挖孔前）...")

            # 计算螺母顶部的绝对Z坐标
            nut_top_z = nut_start_z + nut_height

            # 查找螺母顶部的外边缘（圆形边缘）
            nut_top_edges = blend_tool.find_outer_edges_at_top(
                nut_body,
                nut_radius,
                nut_height,  # 圆柱体高度
                base_x,
                base_y,
                tol=0.01
            )

            # 对螺母顶部外边缘进行倒角（半径根据螺母规格调整）
            nut_blend_radius = min(1.0, nut_radius / 10)  # 倒角半径取螺母半径的1/10，最大1mm
            if nut_top_edges:
                blend_tool.blend_edges(nut_top_edges, nut_blend_radius)
                print(f"螺母顶部外边缘倒角完成，半径: {nut_blend_radius}mm")
            else:
                print("警告：未找到螺母顶部外边缘，尝试备用方法...")
                # 备用方法：查找所有顶部边缘，然后过滤
                all_top_edges = blend_tool.find_body_edges_at_z(nut_body, nut_top_z, tol=0.01)
                if all_top_edges:
                    # 只对距离中心点接近半径的边缘进行倒角
                    filtered_edges = []
                    for edge in all_top_edges:
                        vertices = edge.GetVertices()
                        if len(vertices) > 0:
                            v1 = vertices[0]
                            dist = math.sqrt((v1.X - base_x) ** 2 + (v1.Y - base_y) ** 2)
                            if math.isclose(dist, nut_radius, abs_tol=0.1):
                                filtered_edges.append(edge)

                    if filtered_edges:
                        blend_tool.blend_edges(filtered_edges, nut_blend_radius)
                        print(f"螺母顶部外边缘倒角完成（备用方法），半径: {nut_blend_radius}mm")

            # 2) 创建螺杆（在螺母下方）
            print(
                f"创建螺杆（位置: X={base_x}, Y={base_y}, Z={screw_start_z}，长度={screw_length}，直径={screw_diameter}）...")
            screw_body = self.create_cylinder1(workPart,
                                               x=base_x,
                                               y=base_y,
                                               start_z=screw_start_z,
                                               length=screw_length,
                                               diameter=screw_diameter)

            # 对螺杆底部边缘进行倒角
            print("对螺杆底部边缘进行倒角...")
            screw_bottom_z = screw_start_z  # 螺杆底部Z坐标
            screw_bottom_edges = blend_tool.find_body_edges_at_z(screw_body, screw_bottom_z, tol=0.01)
            print(f"找到 {len(screw_bottom_edges)} 条螺杆底部边缘")

            # 对螺杆底部边缘进行倒角（半径根据螺杆规格调整）
            screw_blend_radius = min(1.0, screw_diameter / 20)  # 倒角半径取螺杆直径的1/20，最大1mm
            if screw_bottom_edges:
                blend_tool.blend_edges(screw_bottom_edges, screw_blend_radius)
                print(f"螺杆底部倒角完成，半径: {screw_blend_radius}mm")

            # 3) 创建六棱柱（在螺母上方，用于挖孔）
            print(f"创建六棱柱（中心位置: X={base_x}, Y={base_y}, Z={hex_start_z}）...")
            hex_body = self.create_hex_prism(workPart,
                                             center_x=base_x,
                                             center_y=base_y,
                                             start_z=hex_start_z,
                                             across_flats_distance=hex_width,
                                             height=hex_height)

            # 4) 布尔运算 - 从螺母中减去六棱柱
            print("执行布尔运算...")
            bool_builder = workPart.Features.CreateBooleanBuilder(NXOpen.Features.BooleanFeature.Null)
            bool_builder.Target = nut_body
            bool_builder.Tool = hex_body
            bool_builder.Operation = NXOpen.Features.BooleanFeature.BooleanType.Subtract
            result_feat = bool_builder.CommitFeature()
            bool_builder.Destroy()

        except Exception as e:
            print(f"错误: {str(e)}")
            import traceback
            print(traceback.format_exc())
            self.theUI.NXMessageBox.Show("错误", NXOpen.NXMessageBox.DialogType.Error, f"建模错误: {str(e)}")

        finally:
            workPart.ModelingViews.WorkView.Fit()


def create_torus_with_composite_holes_and_chamfer_and_screws(
        # 圆环参数
        outer_radius=59.9,
        inner_radius=45.0,
        torus_height=15.0,
        center_x=0.0,
        center_y=0.0,
        center_z=0.0,

        # 倒角参数
        outer_chamfer_distance=1.0,
        inner_chamfer_distance=0.5,
        chamfer_angle=45.0,

        # 组合孔参数
        cyl1_radius=3.3,  # 小圆柱半径（主孔）
        cyl1_height=10.0,  # 小圆柱高度
        cyl2_radius=5.5,  # 大圆柱半径（沉头孔/倒角）
        cyl2_height=6.4,  # 大圆柱高度
        composite_origin_z_offset=0.0,  # 组合圆柱的Z轴偏移

        # 对称参数
        symmetry_axis='X',
        rotation_angle=0.0,

        # 螺丝参数（新增）
        screw_length=15.5,
        screw_diameter=6.0,
        nut_radius=5.0,
        nut_height=6.0,
        hex_width=5.0,
        hex_height=4.0
):
    """创建带倒角的圆环并在其上打对称组合孔，然后安装螺丝"""

    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    # 创建倒角工具
    chamfer_tool = ChamferTool(work_part)


    # 1. 创建圆环（大圆柱减小圆柱）
    # ----------------------------------------------------------
    # 创建外圆柱（目标体）
    outer_builder = work_part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
    outer_builder.Origin = NXOpen.Point3d(center_x, center_y, center_z)
    outer_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
    outer_builder.Diameter.RightHandSide = str(outer_radius * 2)
    outer_builder.Height.RightHandSide = str(torus_height)
    outer_builder.BooleanOption.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    outer_feature = outer_builder.Commit()
    outer_body = outer_feature.GetBodies()[0]
    outer_builder.Destroy()
    print(f"  创建外圆柱完成")

    # 创建内圆柱（工具体）
    inner_builder = work_part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
    inner_builder.Origin = NXOpen.Point3d(center_x, center_y, center_z)
    inner_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
    inner_builder.Diameter.RightHandSide = str(inner_radius * 2)
    inner_builder.Height.RightHandSide = str(torus_height)
    inner_builder.BooleanOption.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
    inner_feature = inner_builder.Commit()
    inner_body = inner_feature.GetBodies()[0]
    inner_builder.Destroy()
    print(f"  创建内圆柱完成")

    # 布尔减得到圆环（外圆柱 - 内圆柱）
    boolean_builder = work_part.Features.CreateBooleanBuilderUsingCollector(
        NXOpen.Features.BooleanFeature.Null
    )
    boolean_builder.Operation = NXOpen.Features.Feature.BooleanType.Subtract
    boolean_builder.Tolerance = 0.001

    rule_options = work_part.ScRuleFactory.CreateRuleOptions()
    rule_options.SetSelectedFromInactive(False)

    # 设置目标体（外圆柱）
    target_collector = work_part.ScCollectors.CreateCollector()
    target_collector.ReplaceRules(
        [work_part.ScRuleFactory.CreateRuleBodyDumb([outer_body], True, rule_options)],
        False
    )
    boolean_builder.TargetBodyCollector = target_collector

    # 设置工具体（内圆柱）
    tool_collector = work_part.ScCollectors.CreateCollector()
    tool_collector.ReplaceRules(
        [work_part.ScRuleFactory.CreateRuleBodyDumb([inner_body], True, rule_options)],
        False
    )
    boolean_builder.ToolBodyCollector = tool_collector

    boolean_feature = boolean_builder.Commit()
    boolean_builder.Destroy()

    # 获取圆环体
    torus_body = list(boolean_feature.GetBodies())[0]
    print(f"  布尔减完成，得到圆环体")

    # 2. 为圆环添加倒角
    # ----------------------------------------------------------
    print(f"\n步骤2: 为圆环添加倒角")

    # 查找边缘
    top_outer, bottom_outer, top_inner, bottom_inner = chamfer_tool.find_cylinder_top_bottom_edges(
        torus_body, outer_radius, inner_radius, center_x, center_y, tol=0.01
    )

    # 添加外圆倒角
    print(f"  外圆倒角: 距离{outer_chamfer_distance}mm, 角度{chamfer_angle}°")
    if top_outer:
        chamfer_tool.chamfer_edges(top_outer, outer_chamfer_distance, chamfer_angle)
        print(f"    - 顶部外圆边: 找到{len(top_outer)}条边")
    if bottom_outer:
        chamfer_tool.chamfer_edges(bottom_outer, outer_chamfer_distance, chamfer_angle)
        print(f"    - 底部外圆边: 找到{len(bottom_outer)}条边")

    # 添加内圆倒角（确保倒角距离不超过内半径）
    inner_chamfer_safe = min(inner_chamfer_distance, inner_radius * 0.4)
    print(f"  内圆倒角: 距离{inner_chamfer_safe}mm, 角度{chamfer_angle}°")
    if top_inner:
        chamfer_tool.chamfer_edges(top_inner, inner_chamfer_safe, chamfer_angle)
        print(f"    - 顶部内圆边: 找到{len(top_inner)}条边")
    if bottom_inner:
        chamfer_tool.chamfer_edges(bottom_inner, inner_chamfer_safe, chamfer_angle)
        print(f"    - 底部内圆边: 找到{len(bottom_inner)}条边")

    # 3. 计算组合孔的中心位置
    # ----------------------------------------------------------
    print(f"\n步骤3: 计算组合孔的位置")

    # 计算中心圆半径
    center_radius = (outer_radius + inner_radius) / 2.0
    print(f"  中心圆半径: {center_radius:.2f}mm")

    # 计算角度
    angle_rad = math.radians(rotation_angle)

    # 计算两个组合孔的中心坐标（X和Y坐标）
    if symmetry_axis.upper() == 'X':
        # 沿X轴对称
        hole1_x = center_x + center_radius * math.cos(angle_rad)
        hole1_y = center_y + center_radius * math.sin(angle_rad)
        hole2_x = center_x - center_radius * math.cos(angle_rad)
        hole2_y = center_y - center_radius * math.sin(angle_rad)
        axis_desc = "X轴"
    else:
        # 沿Y轴对称
        hole1_x = center_x - center_radius * math.sin(angle_rad)
        hole1_y = center_y + center_radius * math.cos(angle_rad)
        hole2_x = center_x + center_radius * math.sin(angle_rad)
        hole2_y = center_y - center_radius * math.cos(angle_rad)
        axis_desc = "Y轴"

    # 计算Z坐标（从圆环顶部开始）
    composite_z = center_z + torus_height + composite_origin_z_offset

    # 4. 创建组合孔并执行布尔减
    # ----------------------------------------------------------
    print(f"\n步骤4: 创建对称组合孔")

    # 创建规则选项（多次使用）
    rule_options = work_part.ScRuleFactory.CreateRuleOptions()
    rule_options.SetSelectedFromInactive(False)

    def create_composite_hole_at_position(x, y, z, hole_index):
        """在指定位置创建组合孔（大圆柱在上，小圆柱在下）"""
        print(f"\n  创建组合孔{hole_index}:")

        # 1. 大圆柱在上（沉头孔/倒角部分）
        print(f"    - 大圆柱（沉头孔/倒角）在上: 半径{cyl2_radius}mm, 高度{cyl2_height}mm")
        large_cyl_builder = work_part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
        large_cyl_builder.Origin = NXOpen.Point3d(x, y, z)
        large_cyl_builder.Direction = NXOpen.Vector3d(0.0, 0.0, -1.0)  # 向下
        large_cyl_builder.Diameter.RightHandSide = str(cyl2_radius * 2)
        large_cyl_builder.Height.RightHandSide = str(cyl2_height)
        large_cyl_builder.BooleanOption.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
        large_cyl_feature = large_cyl_builder.Commit()
        large_cyl_body = large_cyl_feature.GetBodies()[0]
        large_cyl_builder.Destroy()

        # 2. 小圆柱在下（主孔部分）
        print(f"    - 小圆柱（主孔）在下: 半径{cyl1_radius}mm, 高度{cyl1_height}mm")
        small_cyl_builder = work_part.Features.CreateCylinderBuilder(NXOpen.Features.Feature.Null)
        small_cyl_builder.Origin = NXOpen.Point3d(x, y, z - cyl2_height)  # 从大圆柱底部开始
        small_cyl_builder.Direction = NXOpen.Vector3d(0.0, 0.0, -1.0)  # 继续向下
        small_cyl_builder.Diameter.RightHandSide = str(cyl1_radius * 2)
        small_cyl_builder.Height.RightHandSide = str(cyl1_height)
        small_cyl_builder.BooleanOption.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
        small_cyl_feature = small_cyl_builder.Commit()
        small_cyl_body = small_cyl_feature.GetBodies()[0]
        small_cyl_builder.Destroy()

        return large_cyl_body, small_cyl_body

    # 创建第一个组合孔的两个圆柱体（大在上，小在下）
    large_cyl1, small_cyl1 = create_composite_hole_at_position(
        hole1_x, hole1_y, composite_z, 1
    )

    # 创建第二个组合孔的两个圆柱体（大在上，小在下）
    large_cyl2, small_cyl2 = create_composite_hole_at_position(
        hole2_x, hole2_y, composite_z, 2
    )

    # 5. 执行布尔减运算（一次性减去所有圆柱体）
    print(f"\n步骤5: 执行布尔减运算")

    # 创建布尔减构建器
    boolean_builder = work_part.Features.CreateBooleanBuilderUsingCollector(
        NXOpen.Features.BooleanFeature.Null
    )
    boolean_builder.Operation = NXOpen.Features.Feature.BooleanType.Subtract
    boolean_builder.Tolerance = 0.001

    # 设置目标体：带倒角的圆环体
    target_collector = work_part.ScCollectors.CreateCollector()
    target_collector.ReplaceRules(
        [work_part.ScRuleFactory.CreateRuleBodyDumb([torus_body], True, rule_options)],
        False
    )
    boolean_builder.TargetBodyCollector = target_collector

    # 设置工具体：所有四个圆柱体（大圆柱1, 小圆柱1, 大圆柱2, 小圆柱2）
    tool_collector = work_part.ScCollectors.CreateCollector()
    tool_collector.ReplaceRules(
        [
            work_part.ScRuleFactory.CreateRuleBodyDumb([large_cyl1], True, rule_options),
            work_part.ScRuleFactory.CreateRuleBodyDumb([small_cyl1], True, rule_options),
            work_part.ScRuleFactory.CreateRuleBodyDumb([large_cyl2], True, rule_options),
            work_part.ScRuleFactory.CreateRuleBodyDumb([small_cyl2], True, rule_options)
        ],
        False
    )
    boolean_builder.ToolBodyCollector = tool_collector

    print(f"  执行布尔减：圆环 - [大圆柱1(上), 小圆柱1(下), 大圆柱2(上), 小圆柱2(下)]")
    boolean_feature = boolean_builder.Commit()
    boolean_builder.Destroy()

    # 获取最终结果
    final_torus_body = list(boolean_feature.GetBodies())[0]

    # 6. 在组合孔中创建螺丝（新增步骤）
    # ----------------------------------------------------------
    print(f"\n步骤6: 在组合孔中创建螺丝")

    # 计算螺丝的Z坐标基准点（从组合孔顶部减去大圆柱高度）
    screw_base_z = composite_z - cyl2_height

    # 创建螺丝生成器
    creator = ScrewCreator()

    # 创建第一个螺丝
    print(f"  创建螺丝1（位置: X={hole1_x:.2f}, Y={hole1_y:.2f}, Z={screw_base_z:.2f}）")
    creator.create_screw_model(
        screw_length=screw_length,
        base_x=hole1_x,
        base_y=hole1_y,
        base_z=screw_base_z,
        screw_diameter=screw_diameter,
        nut_radius=nut_radius,
        nut_height=nut_height,
        hex_width=hex_width,
        hex_height=hex_height
    )

    # 创建第二个螺丝
    print(f"  创建螺丝2（位置: X={hole2_x:.2f}, Y={hole2_y:.2f}, Z={screw_base_z:.2f}）")
    creator.create_screw_model(
        screw_length=screw_length,
        base_x=hole2_x,
        base_y=hole2_y,
        base_z=screw_base_z,
        screw_diameter=screw_diameter,
        nut_radius=nut_radius,
        nut_height=nut_height,
        hex_width=hex_width,
        hex_height=hex_height
    )

    # 7. 清理并显示
    # ----------------------------------------------------------
    work_part.ModelingViews.WorkView.Fit()


    return {
        'torus_body': final_torus_body,
        'composite_hole_centers': {
            'hole1': (hole1_x, hole1_y, composite_z),
            'hole2': (hole2_x, hole2_y, composite_z)
        },
        'screw_positions': {
            'screw1': (hole1_x, hole1_y, screw_base_z),
            'screw2': (hole2_x, hole2_y, screw_base_z)
        },
        'center_radius': center_radius,
        'torus_parameters': {
            'outer_radius': outer_radius,
            'inner_radius': inner_radius,
            'torus_height': torus_height,
            'symmetry_axis': symmetry_axis
        }
    }


# 单独的螺丝创建函数（保持向后兼容）
def create_screw(screw_length=15.5,
                 base_x=0.0, base_y=0.0, base_z=0.0,
                 screw_diameter=6.0,
                 nut_radius=5.0, nut_height=6.0,
                 hex_width=5.0, hex_height=4.0):
    """创建螺丝钉的主函数（所有参数完全参数化）"""
    creator = ScrewCreator()
    creator.create_screw_model(
        screw_length=screw_length,
        base_x=base_x,
        base_y=base_y,
        base_z=base_z,
        screw_diameter=screw_diameter,
        nut_radius=nut_radius,
        nut_height=nut_height,
        hex_width=hex_width,
        hex_height=hex_height
    )


# 单独创建圆环的函数（保持向后兼容）
def create_torus_with_composite_holes_and_chamfer(
        outer_radius=59.9,
        inner_radius=45.0,
        torus_height=15.0,
        center_x=0.0,
        center_y=0.0,
        center_z=0.0,
        outer_chamfer_distance=1.0,
        inner_chamfer_distance=0.5,
        chamfer_angle=45.0,
        cyl1_radius=3.3,
        cyl1_height=10.0,
        cyl2_radius=5.5,
        cyl2_height=6.4,
        composite_origin_z_offset=0.0,
        symmetry_axis='X',
        rotation_angle=0.0
):
    """创建带倒角的圆环并在其上打对称组合孔"""
    return create_torus_with_composite_holes_and_chamfer_and_screws(
        outer_radius=outer_radius,
        inner_radius=inner_radius,
        torus_height=torus_height,
        center_x=center_x,
        center_y=center_y,
        center_z=center_z,
        outer_chamfer_distance=outer_chamfer_distance,
        inner_chamfer_distance=inner_chamfer_distance,
        chamfer_angle=chamfer_angle,
        cyl1_radius=cyl1_radius,
        cyl1_height=cyl1_height,
        cyl2_radius=cyl2_radius,
        cyl2_height=cyl2_height,
        composite_origin_z_offset=composite_origin_z_offset,
        symmetry_axis=symmetry_axis,
        rotation_angle=rotation_angle,
        screw_length=0,  # 设置为0表示不创建螺丝
        screw_diameter=0,
        nut_radius=0,
        nut_height=0,
        hex_width=0,
        hex_height=0
    )


# 调用示例
if __name__ == "__main__":
    # 完整示例：创建带倒角的圆环、组合孔和螺丝
    result = create_torus_with_composite_holes_and_chamfer_and_screws(
        # 圆环参数
        outer_radius=59.9,  # 外半径
        inner_radius=45.0,  # 内半径
        torus_height=15.0,  # 圆环高度

        # 倒角参数
        outer_chamfer_distance=1.0,  # 外圆倒角距离
        inner_chamfer_distance=0.5,  # 内圆倒角距离
        chamfer_angle=45.0,  # 倒角角度

        # 组合孔参数
        cyl1_radius=3.3,  # 小圆柱半径（主孔）
        cyl1_height=10.0,  # 小圆柱高度
        cyl2_radius=5.5,  # 大圆柱半径（沉头孔/倒角）
        cyl2_height=6.4,  # 大圆柱高度
        composite_origin_z_offset=0.0,  # 组合圆柱的Z轴偏移

        # 对称参数
        symmetry_axis='Y',  # Y轴对称
        rotation_angle=0.0,  # 不旋转（沿X轴）

        # 螺丝参数
        screw_length=15.5,  # 螺杆长度
        screw_diameter=6.0,  # 螺杆直径
        nut_radius=5.0,  # 螺母半径
        nut_height=6.0,  # 螺母高度
        hex_width=5.0,  # 六角对边宽度
        hex_height=4.0  # 六角高度
    )