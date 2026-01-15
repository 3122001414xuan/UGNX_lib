
import sys
import os
import NXOpen # 必须在最顶部导入 NXOpen，避免依赖问题
from .MyFeatureCreator import MyFeatureCreator
import math
from typing import Dict, Any, List  # 添加这行导入
# 核心路径设置代码，精简为一行
# 向上走一级，到达根目录 D:\毕业设计\UGNX_lib
root_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))

# 添加到搜索路径
if root_dir not in sys.path:
    sys.path.append(root_dir)


from MyUGNX  import (
                     create_polygonal_prism,create_conical_frustum,
                     create_cylindrical_prism,create_hollow_cylinder,
                     boolean_subtract,
                     boolean_union,
                     CoordInput,VectorUtils,ChamferTool,EdgeBlendTool,
                     Vec3,LCS,color_faces,get_difference_faces,
                     info
                     )
from .内六角螺丝 import ScrewCreator



# class ChamferTool:
#     """ChamferTool 工具类，用于对边进行斜角处理"""

#     def __init__(self, work_part):
#         self.work_part = work_part

#     def chamfer_edges(self, edges, distance, angle=45.0):
#         if not edges:
#             return None

#         apexRangeChamferBuilder = (
#             self.work_part.Features
#             .DetailFeatureCollection
#             .CreateApexRangeChamferBuilder(
#                 NXOpen.Features.ApexRangeChamfer.Null
#             )
#         )

#         try:
#             edge_manager = apexRangeChamferBuilder.EdgeManager
#             chamferEdgeChainSetBuilder = edge_manager.CreateChamferEdgeChainSetBuilder()

#             chamferEdgeChainSetBuilder.Distance1.SetFormula(str(distance))
#             chamferEdgeChainSetBuilder.Distance2.SetFormula(str(distance))
#             chamferEdgeChainSetBuilder.Angular.SetFormula(str(angle))

#             scCollector = chamferEdgeChainSetBuilder.Edges

#             rules = []
#             for edge in edges:
#                 opt = self.work_part.ScRuleFactory.CreateRuleOptions()
#                 opt.SetSelectedFromInactive(False)

#                 rule = self.work_part.ScRuleFactory.CreateRuleEdgeTangent(
#                     edge,
#                     NXOpen.Edge.Null,
#                     False,
#                     0.05,
#                     True,
#                     False,
#                     opt
#                 )
#                 rules.append(rule)
#                 opt.Dispose()

#             scCollector.ReplaceRules(rules, False)
#             apexRangeChamferBuilder.EdgeManager.EdgeChainSetList.Append(
#                 chamferEdgeChainSetBuilder
#             )

#             apexRangeChamferBuilder.Tolerance = 0.001
#             return apexRangeChamferBuilder.Commit()

#         finally:
#             if 'chamferEdgeChainSetBuilder' in locals():
#                 chamferEdgeChainSetBuilder.Destroy()
#             apexRangeChamferBuilder.Destroy()

#     def find_cylinder_top_bottom_edges(self, body, outer_radius, inner_radius, center_x, center_y, tol=1e-3):
#         """查找圆柱体顶部和底部的圆形边"""
#         top_outer_edges = []
#         bottom_outer_edges = []
#         top_inner_edges = []
#         bottom_inner_edges = []

#         all_edges = []
#         for face in body.GetFaces():
#             all_edges.extend(face.GetEdges())

#         if not all_edges:
#             return top_outer_edges, bottom_outer_edges, top_inner_edges, bottom_inner_edges

#         # 收集所有顶点并找到Z范围
#         all_vertices = []
#         for edge in all_edges:
#             all_vertices.extend(edge.GetVertices())

#         z_vals = [v.Z for v in all_vertices]
#         min_z, max_z = min(z_vals), max(z_vals)

#         # 分类边缘
#         for edge in all_edges:
#             vertices = edge.GetVertices()
#             if len(vertices) < 2:
#                 continue

#             # 检查所有顶点是否在同一个Z平面
#             z_values = [v.Z for v in vertices]
#             if not all(math.isclose(z, z_values[0], abs_tol=tol) for z in z_values):
#                 continue

#             z_val = z_values[0]

#             # 检查是否为圆形（检查第一个顶点）
#             v = vertices[0]
#             dist = math.hypot(v.X - center_x, v.Y - center_y)

#             if math.isclose(dist, outer_radius, abs_tol=tol * 2):
#                 # 外圆边
#                 if math.isclose(z_val, max_z, abs_tol=tol):
#                     top_outer_edges.append(edge)
#                 elif math.isclose(z_val, min_z, abs_tol=tol):
#                     bottom_outer_edges.append(edge)

#             elif math.isclose(dist, inner_radius, abs_tol=tol * 2):
#                 # 内圆边
#                 if math.isclose(z_val, max_z, abs_tol=tol):
#                     top_inner_edges.append(edge)
#                 elif math.isclose(z_val, min_z, abs_tol=tol):
#                     bottom_inner_edges.append(edge)

#         return top_outer_edges, bottom_outer_edges, top_inner_edges, bottom_inner_edges


# class EdgeBlendTool:
#     """EdgeBlendTool 工具类，用于对边进行圆角处理"""

#     def __init__(self, work_part):
#         self.work_part = work_part

#     def blend_edges(self, edges, radius):
#         """核心倒角方法：对指定的边进行圆角处理"""
#         if not edges:
#             return None

#         # 创建倒角构建器
#         builder = self.work_part.Features.CreateEdgeBlendBuilder(NXOpen.Features.Feature.Null)
#         try:
#             # 创建边收集器
#             collector = self.work_part.ScCollectors.CreateCollector()
#             rules = []

#             for edge in edges:
#                 opt = self.work_part.ScRuleFactory.CreateRuleOptions()
#                 # 创建边选择规则
#                 rule = self.work_part.ScRuleFactory.CreateRuleEdgeDumb([edge], opt)
#                 rules.append(rule)
#                 opt.Dispose()

#             # 将规则应用到收集器
#             collector.ReplaceRules(rules, False)
#             collector.AddEvaluationFilter(NXOpen.ScEvaluationFiltertype.LaminarEdge)

#             # 添加边集合并设置圆角半径
#             builder.AddChainset(collector, str(radius))

#             # 提交特征创建
#             return builder.CommitFeature()
#         finally:
#             builder.Destroy()

#     def find_edges_of_face_z(self, face, z_value, tol=1e-3):
#         """查找面上指定Z坐标的边"""
#         edges = []
#         for edge in face.GetEdges():
#             point1, point2 = edge.GetVertices()
#             z1 = point1.Z
#             z2 = point2.Z
#             # 如果边的任一顶点在指定Z坐标附近
#             if math.isclose(z1, z_value, abs_tol=tol) or math.isclose(z2, z_value, abs_tol=tol):
#                 edges.append(edge)
#         return edges

#     def find_body_edges_at_z(self, body, z_value, tol=1e-3):
#         """查找实体上指定Z坐标的所有边"""
#         edges = []
#         for face in body.GetFaces():
#             edges.extend(self.find_edges_of_face_z(face, z_value, tol))
#         return edges

#     def find_outer_edges_at_top(self, body, radius, height, center_x=0, center_y=0, tol=1e-3):
#         """查找圆柱体顶部的外边缘（圆形边缘）"""
#         edges = []
#         top_z = height  # 圆柱体顶部Z坐标

#         for face in body.GetFaces():
#             # 检查这个面是否是圆柱体的侧面
#             if hasattr(face, 'GeometryType'):
#                 if face.GeometryType == NXOpen.Face.GeometryTypes.Cylinder:
#                     # 获取圆柱面
#                     surface = face.GetSurface()
#                     if surface.SurfaceType == NXOpen.Surface.SurfaceTypes.Cylinder:
#                         cylinder = surface
#                         axis_point = cylinder.AxisPoint
#                         axis_dir = cylinder.AxisDirection

#                         # 检查是否是垂直圆柱体
#                         if math.isclose(axis_dir.X, 0, abs_tol=tol) and math.isclose(axis_dir.Y, 0, abs_tol=tol):
#                             # 检查面的顶部边缘
#                             for edge in face.GetEdges():
#                                 # 获取边的顶点
#                                 vertices = edge.GetVertices()
#                                 if len(vertices) >= 2:
#                                     v1 = vertices[0]
#                                     v2 = vertices[1]

#                                     # 检查顶点是否在顶部
#                                     if (math.isclose(v1.Z, top_z, abs_tol=tol) and
#                                             math.isclose(v2.Z, top_z, abs_tol=tol)):
#                                         # 检查顶点是否在圆周上（距离中心点等于半径）
#                                         dist1 = math.sqrt((v1.X - center_x) ** 2 + (v1.Y - center_y) ** 2)
#                                         dist2 = math.sqrt((v2.X - center_x) ** 2 + (v2.Y - center_y) ** 2)

#                                         if (math.isclose(dist1, radius, abs_tol=tol) and
#                                                 math.isclose(dist2, radius, abs_tol=tol)):
#                                             edges.append(edge)

#         # 如果没找到，尝试用Z坐标查找
#         if not edges:
#             Log("使用Z坐标方法查找顶部边缘...")
#             edges = self.find_body_edges_at_z(body, top_z, tol)

#             # 过滤出外边缘（距离中心点接近半径的边）
#             outer_edges = []
#             for edge in edges:
#                 vertices = edge.GetVertices()
#                 if len(vertices) >= 2:
#                     v1 = vertices[0]
#                     dist = math.sqrt((v1.X - center_x) ** 2 + (v1.Y - center_y) ** 2)
#                     if math.isclose(dist, radius, abs_tol=tol * 2):  # 放宽容差
#                         outer_edges.append(edge)

#             return outer_edges

#         return edges




# class ScrewCreator:
#     def __init__(self, lcs: LCS = LCS()):
#         self.theSession = NXOpen.Session.GetSession()
#         self.theUI = NXOpen.UI.GetUI()
#         self.lcs = lcs # 使用传入的坐标系

#     def create_screw_model(
#         self,
#         screw_length: float = 80.0,
#         base_x: float = 0.0,
#         base_y: float = 0.0,
#         base_z: float = 0.0,
#         screw_diameter: float = 25.0,
#         nut_radius: float = 27.0,
#         nut_height: float = 36.0,
#         hex_width: float = 27.0, # 对边距
#         hex_height: float = 15.0,
#     ):
#         """创建完整的螺丝钉结构（所有参数完全参数化）"""
#         workPart = self.theSession.Parts.Work
#         blend_tool = EdgeBlendTool(workPart) # 或者使用您的库工具
#         center = Vec3(base_x, base_y, base_z)

#         try:
#             Log(f"基准点坐标 (螺母底面中心): X={base_x}, Y={base_y}, Z={base_z}")

#             # 计算各部件的位置（相对于基准点）
#             # 螺杆在螺母下方（负Z方向），其顶面与螺母底面重合
#             screw_start_z = base_z - screw_length
#             screw_center = Vec3(base_x, base_y, screw_start_z)

#             # 六棱柱（用于挖孔）位于螺母内部，其顶面与螺母顶面平齐
#             hex_bottom_z = base_z + nut_height - hex_height
#             hex_center = Vec3(base_x, base_y, hex_bottom_z)

#             # 1) 创建螺母圆柱体（以基准点为中心，即底面中心）
#             Log(f"创建螺母圆柱体...")
#             nut_body_feat = create_cylindrical_prism(
#                 radius=nut_radius,
#                 height=nut_height,
#                 center=center,
#                 lcs=self.lcs
#             )
#             nut_body = nut_body_feat.GetBodies()[0]

#             # 对螺母顶部外边缘进行倒角（挖孔前）
#             Log("对螺母圆柱体顶部外边缘进行倒角...")
#             nut_top_z = base_z + nut_height
#             nut_top_edges = blend_tool.find_body_edges_at_z(nut_body, nut_top_z, tol=0.01)
#             nut_blend_radius = min(1.0, nut_radius / 10)
#             if nut_top_edges:
#                 blend_tool.blend_edges(nut_top_edges, nut_blend_radius)
#                 Log(f"螺母顶部外边缘倒角完成，半径: {nut_blend_radius}mm")

#             # 2) 创建螺杆
#             Log(f"创建螺杆...")
#             screw_body_feat = create_cylindrical_prism(
#                 radius=screw_diameter / 2.0,
#                 height=screw_length,
#                 center=screw_center,
#                 lcs=self.lcs
#             )
#             screw_body = screw_body_feat.GetBodies()[0]

#             # 对螺杆底部边缘进行倒角
#             Log("对螺杆底部边缘进行倒角...")
#             screw_bottom_z = screw_start_z
#             screw_bottom_edges = blend_tool.find_body_edges_at_z(screw_body, screw_bottom_z, tol=0.01)
#             screw_blend_radius = min(1.0, screw_diameter / 20)
#             if screw_bottom_edges:
#                 blend_tool.blend_edges(screw_bottom_edges, screw_blend_radius)
#                 Log(f"螺杆底部倒角完成，半径: {screw_blend_radius}mm")

#             # 3) 创建六棱柱（用于挖孔）
#             # 将对边距 (hex_width) 转换为外接圆半径
#             circumradius = hex_width / math.sqrt(3)
#             Log(f"创建六棱柱用于挖孔...")
#             hex_body_feat = create_polygonal_prism(
#                 radius=circumradius,
#                 height=hex_height,
#                 num_sides=6,
#                 center=hex_center,
#                 lcs=self.lcs
#             )

#             # 4) 布尔运算 - 从螺母中减去六棱柱
#             Log("执行布尔运算 (螺母 - 六棱柱)...")
#             final_nut_feat = boolean_subtract(target_feature=nut_body_feat, tool_feature=[hex_body_feat])

#         except Exception as e:
#             Log(f"错误: {str(e)}")
#             import traceback
#             Log(traceback.format_exc())
#             self.theUI.NXMessageBox.Show("错误", NXOpen.NXMessageBox.DialogType.Error, f"建模错误: {str(e)}")
#         finally:
#             workPart.ModelingViews.WorkView.Fit()

def create_torus_with_composite_holes_and_chamfer_and_screws(
    # 圆环参数
    outer_radius: float = 59.9,
    inner_radius: float = 45.0,
    torus_height: float = 15.0,
    center_x: float = 0.0,
    center_y: float = 0.0,
    center_z: float = 0.0,
    # 倒角参数
    outer_chamfer_distance: float = 1.0,
    inner_chamfer_distance: float = 0.5,
    chamfer_angle: float = 45.0,
    # 组合孔参数
    cyl1_radius: float = 3.3,
    cyl1_height: float = 10.0,
    cyl2_radius: float = 5.5,
    cyl2_height: float = 6.4,
    composite_origin_z_offset: float = 0.0,
    # 对称参数
    symmetry_axis: str = 'X',
    rotation_angle: float = 0.0,
    # 螺丝参数
    screw_length: float = 15.5,
    screw_diameter: float = 6.0,
    nut_radius: float = 5.0,
    nut_height: float = 6.0,
    hex_width: float = 5.0,
    hex_height: float = 4.0,
    lcs: LCS = LCS(),
) -> Dict[str, Any]:
    """
    创建带倒角的圆环并在其上打对称组合孔，然后安装螺丝。
    所有基础几何体均使用提供的库函数创建。
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    chamfer_tool = ChamferTool(work_part) # 或者使用您的库工具
    center = Vec3(center_x, center_y, center_z)

    # 1. 创建圆环（大圆柱 - 小圆柱）
    # ----------------------------------------------------------
    info("步骤1: 创建圆环")
    outer_cyl_feat = create_cylindrical_prism(
        radius=outer_radius,
        height=torus_height,
        center=center,
        lcs=lcs
    )
    inner_cyl_feat = create_cylindrical_prism(
        radius=inner_radius,
        height=torus_height,
        center=center,
        lcs=lcs
    )
    torus_feat = boolean_subtract(target_feature=outer_cyl_feat, tool_feature=[inner_cyl_feat])
    torus_body = list(torus_feat.GetBodies())[0]
    info(" 圆环创建完成")

    # 2. 为圆环添加倒角
    # ----------------------------------------------------------
    info("\n步骤2: 为圆环添加倒角")
    top_outer, bottom_outer, top_inner, bottom_inner = chamfer_tool.find_cylinder_top_bottom_edges(
        torus_body, outer_radius, inner_radius, center_x, center_y, tol=0.01
    )
    # 添加外圆倒角
    info(f"  外圆倒角: 距离{outer_chamfer_distance}mm, 角度{chamfer_angle}°")
    if top_outer:
        chamfer_tool.chamfer_edges(top_outer, outer_chamfer_distance, chamfer_angle)
        info(f"    - 顶部外圆边: 找到{len(top_outer)}条边")
    if bottom_outer:
        chamfer_tool.chamfer_edges(bottom_outer, outer_chamfer_distance, chamfer_angle)
        info(f"    - 底部外圆边: 找到{len(bottom_outer)}条边")

    # 添加内圆倒角（确保倒角距离不超过内半径）
    inner_chamfer_safe = min(inner_chamfer_distance, inner_radius * 0.4)
    info(f"  内圆倒角: 距离{inner_chamfer_safe}mm, 角度{chamfer_angle}°")
    if top_inner:
        chamfer_tool.chamfer_edges(top_inner, inner_chamfer_safe, chamfer_angle)
        info(f"    - 顶部内圆边: 找到{len(top_inner)}条边")
    if bottom_inner:
        chamfer_tool.chamfer_edges(bottom_inner, inner_chamfer_safe, chamfer_angle)
        info(f"    - 底部内圆边: 找到{len(bottom_inner)}条边")


    # 3 & 4. 计算孔位并创建组合孔
    # ----------------------------------------------------------
    info("\n步骤3 & 4: 计算并创建对称组合孔")
    center_radius = (outer_radius + inner_radius) / 2.0
    angle_rad = math.radians(rotation_angle)

    if symmetry_axis.upper() == 'X':
        hole1_x = center_x + center_radius * math.cos(angle_rad)
        hole1_y = center_y + center_radius * math.sin(angle_rad)
        hole2_x = center_x - center_radius * math.cos(angle_rad)
        hole2_y = center_y - center_radius * math.sin(angle_rad)
    else:
        hole1_x = center_x - center_radius * math.sin(angle_rad)
        hole1_y = center_y + center_radius * math.cos(angle_rad)
        hole2_x = center_x + center_radius * math.sin(angle_rad)
        hole2_y = center_y - center_radius * math.cos(angle_rad)

    # 组合孔的Z坐标（孔的顶面）
    composite_z = center_z + torus_height + composite_origin_z_offset

    def create_composite_hole_at_position(x, y, z, hole_index):
        """使用库函数创建组合孔"""
        info(f"\n 创建组合孔{hole_index}:")
        # 大圆柱（沉头孔）在上
        large_cyl_center = Vec3(x, y, z - cyl2_height) # 库函数要求底面中心
        large_cyl_feat = create_cylindrical_prism(
            radius=cyl2_radius,
            height=cyl2_height,
            center=large_cyl_center,
            lcs=lcs
        )
        # 小圆柱（主孔）在下
        small_cyl_center = Vec3(x, y, z - cyl2_height - cyl1_height)
        small_cyl_feat = create_cylindrical_prism(
            radius=cyl1_radius,
            height=cyl1_height,
            center=small_cyl_center,
            lcs=lcs
        )
        return large_cyl_feat, small_cyl_feat

    large_cyl1, small_cyl1 = create_composite_hole_at_position(hole1_x, hole1_y, composite_z, 1)
    large_cyl2, small_cyl2 = create_composite_hole_at_position(hole2_x, hole2_y, composite_z, 2)

    # 5. 执行布尔减运算
    # ----------------------------------------------------------
    info("\n步骤5: 执行布尔减运算")
    all_hole_tools = [large_cyl1, small_cyl1, large_cyl2, small_cyl2]
    final_torus_feat = boolean_subtract(target_feature=torus_feat, tool_feature=all_hole_tools)
    final_torus_body = list(final_torus_feat.GetBodies())[0]

    # 6. 在组合孔中创建螺丝
    # ----------------------------------------------------------
    info("\n步骤6: 在组合孔中创建螺丝")
    # 螺丝的基准点（螺母底面中心）位于组合孔主孔的顶面
    screw_base_z = composite_z - cyl2_height
    creator = ScrewCreator(lcs=lcs)

    creator.create_screw_model(
        screw_length=screw_length,
        base_x=hole1_x,
        base_y=hole1_y,
        base_z=screw_base_z,
        screw_diameter=screw_diameter,
        nut_radius=nut_radius,
        nut_height=nut_height,
        hex_width=hex_width,
        hex_height=hex_height,
    )
    creator.create_screw_model(
        screw_length=screw_length,
        base_x=hole2_x,
        base_y=hole2_y,
        base_z=screw_base_z,
        screw_diameter=screw_diameter,
        nut_radius=nut_radius,
        nut_height=nut_height,
        hex_width=hex_width,
        hex_height=hex_height,
    )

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
    }



class PositioningCreator(MyFeatureCreator):
    def __init__(
        self,
        base_features: List[NXOpen.Features.Feature]=None,
        lcs: LCS = LCS()
    ):
        super().__init__()
        self.base_features = base_features
        self.lcs = lcs
        self.outer_radius: float = 60.0
        self.inner_radius: float = 45.0
        self.torus_height: float = 15.0
        self.work_part = NXOpen.Session.GetSession().Parts.Work
    def create_hollow_cylinder(self, center: CoordInput):
        center=VectorUtils.to_vec3(center)
        feature=create_hollow_cylinder(
            outer_radius=self.outer_radius,
            inner_radius=self.inner_radius,
            height=self.torus_height,
            center=center,
            lcs=self.lcs
        )
        tool=ChamferTool(work_part=self.work_part,lcs=self.lcs)
        #外环倒角
        edges=tool.find_torus_circle_edge(bodys=feature, center=center, radius=self.outer_radius) + tool.find_torus_circle_edge(bodys=feature, center=center+Vec3(0.0,0.0,self.torus_height), radius=self.outer_radius)
        tool.chamfer_edges(edges, 1.0)
        #内环倒角
        edges=tool.find_torus_circle_edge(bodys=feature, center=center, radius=self.inner_radius)+tool.find_torus_circle_edge(bodys=feature, center=center+Vec3(0.0,0.0,self.torus_height), radius=self.inner_radius)
        tool.chamfer_edges(edges, 0.5)
        self.features.append(feature)
        return feature
    def create_Screw(self, center: CoordInput):
        center=VectorUtils.to_vec3(center)
        features=[feature for feature in self.base_features]+self.features
        screw=ScrewCreator(head_radius=5.0, head_height=5.0, 
                     shaft_radius=3.0, shaft_length=20.0,
                     thread_length=5.0, lcs=self.lcs,
                     base_features=features
                     )
        screw.create(center=center+Vec3(0.0,(self.outer_radius+self.inner_radius)/2,-10.0))
        screw.create(center=center+Vec3(0.0,-(self.outer_radius+self.inner_radius)/2,-10.0))
    def create_hole(self,center: CoordInput = (0.0, 0.0, 0.0)):
        """在基体上打孔（可选）"""
        if self.base_features is None:
            return
        cylinder=create_cylindrical_prism(
            radius=self.inner_radius+0.5,
            height=self.torus_height,
            center=center,
            lcs=self.lcs
        )
        boolean_subtract(self.base_features,[cylinder])
        pass
    def create(self, center: CoordInput = (0.0, 0.0, 0.0)):
        self.create_hole(center)
        self.create_hollow_cylinder(center)
        self.create_Screw(center)
        pass
