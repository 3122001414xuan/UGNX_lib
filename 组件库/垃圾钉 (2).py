# -*- coding: utf-8 -*-
import math
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.UF

PI=3.14159265
def MyPrint(text):
    session=NXOpen.Session.GetSession()
    lw=session.ListingWindow
    lw.Open()
    lw.WriteLine(str(text))

class MyCurve:    # 简单曲线类，用于管理曲线的属性
    
    def __init__(self, work_part, name="Curve"):
        # 初始化曲线
        self.work_part = work_part
        self.name = name
    def create_line(self, start_point:NXOpen.Point3d, end_point:NXOpen.Point3d):
        # 创建直线曲线
        line = self.work_part.Curves.CreateLine(start_point, end_point)
        return line
    def create_circle(self, center:NXOpen.Point3d, radius):
        center_point = NXOpen.Point3d(center.X, center.Y, center.Z)

        # X方向 = 圆的0°方向
        x_dir = NXOpen.Vector3d(1.0, 0.0, center_point.Z)

        # Y方向 = 圆的90°方向
        y_dir = NXOpen.Vector3d(0.0, 1.0, center_point.Z)

        start_angle = 0.0
        end_angle = 2 * PI  # 2*pi

        arc = self.work_part.Curves.CreateArc(
            center_point,
            x_dir,  # 必须是 Vector3d
            y_dir,  # 必须是 Vector3d
            radius,
            start_angle,
            end_angle
        )
        return arc
    def create_ellipse(self, center:NXOpen.Point3d, major, minor):
        center_point = NXOpen.Point3d(center.X, center.Y, center.Z)

        # 主轴方向（X方向）
        x_dir = NXOpen.Vector3d(1.0, 0.0,center_point.Z)

        # 副轴方向（Y方向）
        y_dir = NXOpen.Vector3d(0.0, 1.0, center_point.Z)

        start_angle = 0.0
        end_angle = 2 * PI  # 2*pi

        ellipse = self.work_part.Curves.CreateEllipse(
            center_point,
            x_dir,
            y_dir,
            major,
            minor,
            start_angle,
            end_angle
        )
        return ellipse
    def create_axis(self, point_start:NXOpen.Point3d, point_end:NXOpen.Point3d):
        axis_start = point_start
        axis_end = point_end
        axis_line = self.work_part.Curves.CreateLine(axis_start, axis_end)
        # 设置旋转轴
        direction = self.work_part.Directions.CreateDirection(
            axis_line,
            NXOpen.Sense.Forward,
            NXOpen.SmartObject.UpdateOption.WithinModeling
        )
        axis = self.work_part.Axes.CreateAxis(NXOpen.Point.Null, direction,
                                        NXOpen.SmartObject.UpdateOption.WithinModeling)
        axis.Point = NXOpen.Point.Null
        axis.Evaluate()
        axis_line.Blank()
        return axis
    def creat_curve_from_points(self, points):
        """通过点列表创建样条曲线"""
        if len(points) < 2:
            return None
        spline = self.work_part.Curves.CreateSpline(points)
        return spline
    def create_point(self, pt: NXOpen.Point3d):
        """创建一个点对象（可用于辅助定位）"""
        point_obj = self.work_part.Points.CreatePoint(pt)
        point_obj.SetVisibility(True)
        return point_obj

class MyPolygon:
    # 简单多边形类，用于管理多边形的点和边  
    def __init__(self, work_part, name="Polygon"):
        # 初始化多边形
        self.work_part = work_part
        self.name = name
        self.points = []      # 存储多边形顶点坐标
        self.edges = []       # 存储多边形的边（NX Line对象）
        self.is_visible = True
        self.number_of_sides = 0
    def add_point(self, point):
        self.points.append(point)
        self.number_of_sides += 1
    def create(self):
        # 创建多边形边
        for i in range(self.number_of_sides):
            start_point = self.points[i]
            end_point = self.points[(i + 1) % self.number_of_sides]
            line = self.work_part.Curves.CreateLine(start_point, end_point)
            self.edges.append(line)   
    def show(self, visible=True):
        
        if self.is_visible == visible:
            return
        self.is_visible = visible
        for edge in self.edges:
            if visible:
                edge.Unblank()
            else:
                edge.Blank()

    def get_visibility(self):
        # 获取多边形可见性状态
        return self.is_visible

#===================正多边形创建器===================
class PolygonCreator:
    
    def __init__(self, work_part):
        # 初始化创建器
        self.work_part = work_part
        self.the_session = NXOpen.Session.GetSession()
    
    def create_regular_polygon(self, center, radius, sides):
       
        if sides < 3:
            raise ValueError("Number of sides must be >= 3")
        
        # 计算多边形顶点坐标
        polygon = MyPolygon(self.work_part, "Polygon")
        for i in range(sides):
            angle = 2 * math.pi * i / sides
            x = center.X + radius * math.cos(angle)
            y = center.Y + radius * math.sin(angle)
            z = center.Z
            polygon.add_point(NXOpen.Point3d(x, y, z))
        
        # 创建多边形边
        polygon.create()
        return polygon
    
    def CreateMyPolygon(self,polygon):
        return self.work_part.Curves.CreateCombineCurves(polygon.edges)
#===================截面创建器===================
class SectionCreator:
    
    def __init__(self, work_part):
        # 初始化创建器
        self.work_part = work_part
        self.the_session = NXOpen.Session.GetSession()
    
    def create_section_from_MyPolygon(self, polygon: MyPolygon):
         # 创建截面
        section = self.work_part.Sections.CreateSection(0.00095, 0.001, 0.05)
        section.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyCurves)
        section.AllowSelfIntersection(True)
        section.DistanceTolerance = 0.001
        section.ChainingTolerance = 0.00095

        # 将多边形边添加到截面
        for i, line in enumerate(polygon.edges):
            selectionIntentRuleOptions = self.work_part.ScRuleFactory.CreateRuleOptions()
            selectionIntentRuleOptions.SetSelectedFromInactive(False)
            
            curves = [NXOpen.IBaseCurve.Null] * 1 
            curves[0] = line
            curveDumbRule = self.work_part.ScRuleFactory.CreateRuleBaseCurveDumb(curves, selectionIntentRuleOptions)
            selectionIntentRuleOptions.Dispose()
            rules = [None] * 1 
            rules[0] = curveDumbRule
            helpPoint = NXOpen.Point3d(0.0, 0.0, 0.0)
            section.AddToSection(rules, NXOpen.NXObject.Null, NXOpen.NXObject.Null, NXOpen.NXObject.Null, helpPoint, NXOpen.Section.Mode.Create, False)

        return section
    
    def create_section_from_curves(self, curves):
        # 创建截面
        section = self.work_part.Sections.CreateSection(0.00095, 0.001, 0.05)
        section.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyCurves)
        section.AllowSelfIntersection(True)
        section.DistanceTolerance = 0.001
        section.ChainingTolerance = 0.00095

        # 将曲线添加到截面
        for i, curve in enumerate(curves):
            selectionIntentRuleOptions = self.work_part.ScRuleFactory.CreateRuleOptions()
            selectionIntentRuleOptions.SetSelectedFromInactive(False)
            
            curves_array = [NXOpen.IBaseCurve.Null] * 1 
            curves_array[0] = curve
            curveDumbRule = self.work_part.ScRuleFactory.CreateRuleBaseCurveDumb(curves_array, selectionIntentRuleOptions)
            selectionIntentRuleOptions.Dispose()
            rules = [None] * 1 
            rules[0] = curveDumbRule
            helpPoint = NXOpen.Point3d(0.0, 0.0, 0.0)
            section.AddToSection(rules, NXOpen.NXObject.Null
                                 , NXOpen.NXObject.Null
                                 , NXOpen.NXObject.Null
                                 , helpPoint
                                 , NXOpen.Section.Mode.Create
                                 , False)

        return section
#==================== 边工具类 ====================
class edge_tool:
    """边工具类，用于边的查找和操作"""
    def __init__(self, work_part=None):
        if work_part is None:
            session = NXOpen.Session.GetSession()
            work_part = session.Parts.Work
        self.work_part = work_part

    def find_edges_of_face_x(self, face, x1, x2, tol=1e-3):
        """查找面上两端点 X 坐标分别为 x1 和 x2 的边（顺序无关）"""
        edges = []
        for edge in face.GetEdges():
            pt1, pt2 = edge.GetVertices()
            a1, a2 = pt1.X, pt2.X
            if (math.isclose(a1, x1, abs_tol=tol) and math.isclose(a2, x2, abs_tol=tol)) or \
               (math.isclose(a1, x2, abs_tol=tol) and math.isclose(a2, x1, abs_tol=tol)):
                edges.append(edge)
        return edges

    def find_edges_of_face_y(self, face, y1, y2, tol=1e-3):
        """查找面上两端点 Y 坐标分别为 y1 和 y2 的边（顺序无关）"""
        edges = []
        for edge in face.GetEdges():
            pt1, pt2 = edge.GetVertices()
            a1, a2 = pt1.Y, pt2.Y
            if (math.isclose(a1, y1, abs_tol=tol) and math.isclose(a2, y2, abs_tol=tol)) or \
               (math.isclose(a1, y2, abs_tol=tol) and math.isclose(a2, y1, abs_tol=tol)):
                edges.append(edge)
        return edges

    def find_edges_of_face_z(self, face, z1, z2, tol=1e-3):
        """查找面上两端点 Z 坐标分别为 z1 和 z2 的边（顺序无关）"""
        edges = []
        for edge in face.GetEdges():
            pt1, pt2 = edge.GetVertices()
            a1, a2 = pt1.Z, pt2.Z
            if (math.isclose(a1, z1, abs_tol=tol) and math.isclose(a2, z2, abs_tol=tol)) or \
               (math.isclose(a1, z2, abs_tol=tol) and math.isclose(a2, z1, abs_tol=tol)):
                edges.append(edge)
        return edges

    # ==================== 体级边查找（双坐标参数） ====================

    def find_body_edges_at_x(self, body, x1, x2, tol=1e-3):
        """在实体中查找所有 X 坐标从 x1 到 x2 的边"""
        edges = []
        for face in body.GetFaces():
            edges.extend(self.find_edges_of_face_x(face, x1, x2, tol))
        return edges

    def find_body_edges_at_y(self, body, y1, y2, tol=1e-3):
        """在实体中查找所有 Y 坐标从 y1 到 y2 的边"""
        edges = []
        for face in body.GetFaces():
            edges.extend(self.find_edges_of_face_y(face, y1, y2, tol))
        return edges

    def find_body_edges_at_z(self, body, z1, z2, tol=1e-3):
        """在实体中查找所有 Z 坐标从 z1 到 z2 的边"""
        edges = []
        for face in body.GetFaces():
            edges.extend(self.find_edges_of_face_z(face, z1, z2, tol))
        return edges
#==================== 边倒圆工具类 ====================
class EdgeBlendTool(edge_tool):
    """Edge Blend 工具类，用于边倒圆操作"""
    def __init__(self, work_part=None):
        super().__init__(work_part)
    def blend_edges(self, edges, radius):
        if not edges:
            return None
        builder = self.work_part.Features.CreateEdgeBlendBuilder(NXOpen.Features.Feature.Null)
        try:
            collector = self.work_part.ScCollectors.CreateCollector()
            rules = []
            for edge in edges:
                opt = self.work_part.ScRuleFactory.CreateRuleOptions()
                rule = self.work_part.ScRuleFactory.CreateRuleEdgeDumb([edge], opt)
                rules.append(rule)
                opt.Dispose()
            collector.ReplaceRules(rules, False)
            collector.AddEvaluationFilter(NXOpen.ScEvaluationFiltertype.LaminarEdge)
            builder.AddChainset(collector, str(radius))
            feature =builder.CommitFeature()
            return feature
        finally:
            builder.Destroy()
#==================== 边倒斜角工具类 ====================
class ChamferTool(edge_tool):
    """Chamfer 工具类，用于对边执行倒斜角操作"""
    
    def __init__(self, work_part=None):
        super().__init__(work_part)


    def chamfer_edges(self, edges, distance1, distance2=None, angle_deg=None):
            if not edges:
                return None

            wp = self.work_part

            builder = wp.Features.DetailFeatureCollection \
                .CreateApexRangeChamferBuilder(
                    NXOpen.Features.ApexRangeChamfer.Null
                )

            try:
                builder.Tolerance = 0.001

                # 1️⃣ 创建 Edge Chain
                chain = builder.EdgeManager.CreateChamferEdgeChainSetBuilder()

                # 2️⃣ ⚠️ 必须 Append（这是你之前踩的坑）
                builder.EdgeManager.EdgeChainSetList.Append(chain)

                # 3️⃣ 距离设置
                if distance2 is None:
                    distance2 = distance1

                chain.Distance1.SetFormula(str(distance1))
                chain.Distance2.SetFormula(str(distance2))

                # 4️⃣ 角度倒角（只有设置了才生效）
                if angle_deg is not None:
                    chain.Angular.SetFormula(str(angle_deg))

                # 5️⃣ 选边（Dumb Rule）
                rules = []
                for edge in edges:
                    opt = wp.ScRuleFactory.CreateRuleOptions()
                    rule = wp.ScRuleFactory.CreateRuleEdgeDumb([edge], opt)
                    rules.append(rule)
                    opt.Dispose()

                chain.Edges.ReplaceRules(rules, False)

                # 6️⃣ 提交
                return builder.Commit()

            finally:
                chain.Destroy()
                builder.Destroy()
#==================== 特征构建器类 ====================
class MyBuilder:
    # 简单构建器类，用于管理特征构建器和属性
    def __init__(self, work_part, feature_type):
        # 初始化构建器
        
        self.work_part = work_part
        self.feature_type = feature_type
        self.builder = None
    # 创建放样特征
    def loft_Sections(self, sections):
        loft_builder = self.work_part.Features.CreateThroughCurvesBuilder(None)
        # 设置放样类型
        loft_builder.PatchType = loft_builder.PatchTypes.Multiple
        loft_builder.BodyPreference = loft_builder.BodyPreferenceTypes.Solid

        for section in sections:
            loft_builder.SectionsList.Append(section)

        # Alignment（对齐两截面）
        loft_builder.Alignment.SetSections(sections)
        # 提交特征
        loft_feature = loft_builder.CommitFeature()
        loft_builder.Destroy()

        return loft_feature
    # 创建拉伸特征
    def extrude_Section(self, section, height):
        extrude_builder = self.work_part.Features.CreateExtrudeBuilder(NXOpen.Features.Feature.Null)
        extrude_builder.Section = section

        extrude_builder.Direction = self.work_part.Directions.CreateDirection(
            NXOpen.Point3d(0.0, 0.0, 0.0),
            NXOpen.Vector3d(0.0, 0.0, 1.0),
            NXOpen.SmartObject.UpdateOption.WithinModeling
        )
        extrude_builder.Limits.EndExtend.Value.SetFormula(str(height))

        feat = extrude_builder.CommitFeature()
        extrude_builder.Destroy()
        return feat
# ==================== 圆台 ====================
def create_conical_frustum(
    bottom_radius, top_radius, height,
    center=NXOpen.Point3d(0.0, 0.0, 0.0)
):
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    cure = MyCurve(work_part)
    bottom_center = NXOpen.Point3d(center.X, center.Y, center.Z)
    top_center = NXOpen.Point3d(center.X, center.Y, center.Z + height)

    bottom_circle = cure.create_ellipse(bottom_center, bottom_radius, bottom_radius)
    top_circle = cure.create_ellipse(top_center, top_radius, top_radius)

    section_creator = SectionCreator(work_part)
    section1 = section_creator.create_section_from_curves([bottom_circle])
    section2 = section_creator.create_section_from_curves([top_circle])

    my_builder = MyBuilder(work_part, "Loft")
    loft_feature = my_builder.loft_Sections([section1, section2])
    bottom_circle.Blank()
    top_circle.Blank()
    return loft_feature
# ==================== 多棱柱 ====================
def create_polygonal_prism(
    radius, height, num_sides,
    center=NXOpen.Point3d(0.0, 0.0, 0.0)
):
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    base_center = NXOpen.Point3d(center.X, center.Y, center.Z)
    polygon_creator = PolygonCreator(work_part)
    polygon = polygon_creator.create_regular_polygon(base_center, radius, num_sides)
    
    section_creator = SectionCreator(work_part)
    section = section_creator.create_section_from_MyPolygon(polygon)

    my_builder = MyBuilder(work_part, "Extrude")
    extrude_feature = my_builder.extrude_Section(section, height)
    polygon.show(visible=False)
    return extrude_feature
# ==================== 圆柱体 ====================
def create_cylindrical_prism(
    radius, height,
    center=NXOpen.Point3d(0.0, 0.0, 0.0)
):
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    
    cure = MyCurve(work_part)
    base_center = NXOpen.Point3d(center.X, center.Y, center.Z)
    circle = cure.create_ellipse(base_center, radius, radius)

    section_creator = SectionCreator(work_part)
    section = section_creator.create_section_from_curves([circle])

    my_builder = MyBuilder(work_part, "Extrude")
    extrude_feature = my_builder.extrude_Section(section, height)
    circle.Blank()
    return extrude_feature
# ==================== 空心圆柱 ====================
def create_hollow_cylinder(
    outer_radius, inner_radius, height,
    center=NXOpen.Point3d(0.0, 0.0, 0.0)
):
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    
    cure = MyCurve(work_part)
    base_center = NXOpen.Point3d(center.X, center.Y, center.Z)
    outer_circle = cure.create_ellipse(base_center, outer_radius, outer_radius)
    inner_circle = cure.create_ellipse(base_center, inner_radius, inner_radius)

    section_creator = SectionCreator(work_part)
    outer_section = section_creator.create_section_from_curves([outer_circle])
    inner_section = section_creator.create_section_from_curves([inner_circle])

    my_builder = MyBuilder(work_part, "Extrude")
    outer_extrude_feature = my_builder.extrude_Section(outer_section, height)
    inner_extrude_feature = my_builder.extrude_Section(inner_section, height)
    outer_circle.Blank()
    inner_circle.Blank()

    # 执行布尔减法
    hollow_cylinder_feature = boolean_subtract(outer_extrude_feature, inner_extrude_feature)
    return hollow_cylinder_feature
# ==================== 布尔减法 ====================
def boolean_subtract(target_feature, tool_feature):
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    # 创建布尔运算 Builder
    boolean_builder = work_part.Features.CreateBooleanBuilder(None)
    boolean_builder.Target = target_feature.GetBodies()[0]
    boolean_builder.Tools.Add(tool_feature.GetBodies()[0])
     # 设置布尔类型为 Subtract
    boolean_builder.Operation = NXOpen.Features.Feature.BooleanType.Subtract
    result_feature = boolean_builder.CommitFeature()
    boolean_builder.Destroy()
    return result_feature
# ==================== 布尔加法 ====================
def boolean_union(target_feature, tool_feature):
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    # 创建布尔运算 Builder
    boolean_builder = work_part.Features.CreateBooleanBuilder(None)
    boolean_builder.Target = target_feature.GetBodies()[0]
    boolean_builder.Tools.Add(tool_feature.GetBodies()[0])
    # 设置布尔类型为 Add（加法）
    boolean_builder.Operation = NXOpen.Features.Feature.BooleanType.Unite  # Unite 对应布尔加法
    result_feature = boolean_builder.CommitFeature()
    boolean_builder.Destroy()
    return result_feature
#给物体上色
def color_body(feature, color_index):
    """为实体着色"""
    session = NXOpen.Session.GetSession()
    bodies = feature.GetBodies()
    if len(bodies) > 0:
        dispMod = session.DisplayManager.NewDisplayModification()
        dispMod.ApplyToAllFaces = True
        dispMod.NewColor = color_index
        dispMod.Apply(bodies)
        dispMod.Dispose()

#垃圾钉组件
def create_garbage_pin_assembly():
    """
    使用 MyUGNX 组件完整构建垃圾钉组件：
    1. 带六角孔的中心销（圆柱，非圆台）
    2. 外围空心大套筒
    """

    # 创建圆柱体销
    frustum_feat2 = create_cylindrical_prism(
        radius=3.0,
        height=10.0,
        center=NXOpen.Point3d(0.0, 0.0, 0.0)
    )
    # 对圆柱体销的底面进行倒斜角处理
    chamfer = ChamferTool()
    chamfer.chamfer_edges(chamfer.find_body_edges_at_z(frustum_feat2.GetBodies()[0], 0.0,0.0), distance1=0.5)

    # 圆台底面中心在 (0, 0, 10)，高度3.6 → Z范围 [10, 13.6]
    frustum_feat = create_conical_frustum(
        bottom_radius=3.0,
        top_radius=6.0,
        height=3.6,
        center=NXOpen.Point3d(0.0, 0.0, 10.0)
    )

    # 创建六棱柱工具体
    hex_tool_feat = create_polygonal_prism(
        radius=2.3094,         # 计算得出，确保内切圆半径为2.0
        height=3.0,
        num_sides=6,
        center=NXOpen.Point3d(0.0, 0.0, 10.0+3.6-3.0)  # 顶面与圆台对齐
    )

    # 布尔减法：圆台 - 六棱柱
    hollow_pin = boolean_subtract(
        target_feature=frustum_feat,
        tool_feature=hex_tool_feat
    )
    # 合并销和带孔圆台
    complete_pin = boolean_union(
        target_feature=hollow_pin,
        tool_feature=frustum_feat2
    )
    #灰色上色
    color_body(complete_pin, color_index=10)  # 给中心销上色

    #外筒套
    buttom_z=10.0-0.2  #非对齐，与圆台底面错开0.2mm
    hollow_tube = create_cylindrical_prism(
        radius=10.0,
        height=5.0,
        center=NXOpen.Point3d(0.0, 0.0, buttom_z)
    )

    edges = chamfer.find_body_edges_at_z(hollow_tube.GetBodies()[0],buttom_z , buttom_z)+chamfer.find_body_edges_at_z(hollow_tube.GetBodies()[0], buttom_z+5.0, buttom_z+5.0)
    chamfer.chamfer_edges(edges, distance1=0.5)
    #在外筒上挖孔
    # 圆台底面中心在 (0, 0, buttom_z+5.0)，高度3.85 → Z范围 [buttom_z, buttom_z+3.85]
    inner_hole = create_conical_frustum(
        bottom_radius=3.25,
        top_radius=7.1,
        height=3.85,
        center=NXOpen.Point3d(0.0, 0.0, buttom_z+5.0-3.85)
    )
    buttom_hole = create_cylindrical_prism(
        radius=3.25,
        height=5.0-3.85,
        center=NXOpen.Point3d(0.0, 0.0, buttom_z)
    )
    hollow_tube = boolean_subtract(
        target_feature=hollow_tube,
        tool_feature=inner_hole
    )
    hollow_tube = boolean_subtract(
        target_feature=hollow_tube,
        tool_feature=buttom_hole
    )
    #蓝色上色
    color_body(hollow_tube, color_index=5)  # 给外筒
# #限位柱
# def create_limit_post():
#     """创建限位柱模型"""
#    # 下段空心圆柱
#     lower_cyl = create_hollow_cylinder(
#         outer_radius=17.5,
#         inner_radius=12.5,
#         height=31.0,
#         center=NXOpen.Point3d(0.0, 0.0, 0.0)
#     )
#     # 上段空心圆柱（顶端衔接）
#     upper_center = NXOpen.Point3d(0.0, 0.0, 31.0)
#     upper_cyl = create_hollow_cylinder(
#         outer_radius=20.0,
#         inner_radius=12.5,
#         height=8.0,
#         center=upper_center
#     )
#     # 组合两个空心圆柱（布尔加法）
#     component = boolean_union(lower_cyl, upper_cyl)
#     return component


#===================== 主程序入口 ====================
def main():
    create_garbage_pin_assembly()

if __name__ == "__main__":
    main()
