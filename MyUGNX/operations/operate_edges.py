import NXOpen 
import math
from ..nx_linalg import * 
from ..utils.geom_types import *
#注1：该代码提供了基于边的一些操作

#边工具基类
class edge_tool:
    """边工具类，用于边的查找和操作"""
    def __init__(self, work_part=None,lcs: LCS = LCS()):
        if work_part is None:
            session = NXOpen.Session.GetSession()
            work_part = session.Parts.Work
        self.work_part = work_part
        self.lcs = lcs

    def find_edges_of_face_x(self, faces:FaceInput, x1, x2, tol=1e-3):
        """查找面上两端点 X 坐标分别为 x1 和 x2 的边（顺序无关）"""
        faces=GeomConverter.to_faces(faces)
        edges = []
        for face in faces:
            for edge in face.GetEdges():
                pt1, pt2 = edge.GetVertices()
                pt1=self.lcs.global_to_local(VectorUtils.to_vec3(pt1))
                pt2=self.lcs.global_to_local(VectorUtils.to_vec3(pt2))
                a1, a2 = pt1.x, pt2.x
                if (math.isclose(a1, x1, abs_tol=tol) and math.isclose(a2, x2, abs_tol=tol)) or \
                (math.isclose(a1, x2, abs_tol=tol) and math.isclose(a2, x1, abs_tol=tol)):
                    edges.append(edge)
        return edges

    def find_edges_of_face_y(self, faces:FaceInput, y1, y2, tol=1e-3):
        """查找面上两端点 Y 坐标分别为 y1 和 y2 的边（顺序无关）"""
        faces=GeomConverter.to_faces(faces)
        edges = []
        for face in faces:
            for edge in face.GetEdges():
                pt1, pt2 = edge.GetVertices()
                pt1=self.lcs.global_to_local(VectorUtils.to_vec3(pt1))
                pt2=self.lcs.global_to_local(VectorUtils.to_vec3(pt2))
                a1, a2 = pt1.y, pt2.y
                if (math.isclose(a1, y1, abs_tol=tol) and math.isclose(a2, y2, abs_tol=tol)) or \
                (math.isclose(a1, y2, abs_tol=tol) and math.isclose(a2, y1, abs_tol=tol)):
                    edges.append(edge)
        return edges

    def find_edges_of_face_z(self, faces:FaceInput, z1, z2, tol=1e-3):
        """查找面上两端点 Z 坐标分别为 z1 和 z2 的边（顺序无关）"""
        faces=GeomConverter.to_faces(faces)
        edges = []
        for face in faces:
            for edge in face.GetEdges():
                pt1, pt2 = edge.GetVertices()
                pt1=self.lcs.global_to_local(VectorUtils.to_vec3(pt1))
                pt2=self.lcs.global_to_local(VectorUtils.to_vec3(pt2))
                a1, a2 = pt1.z, pt2.z
                if (math.isclose(a1, z1, abs_tol=tol) and math.isclose(a2, z2, abs_tol=tol)) or \
                (math.isclose(a1, z2, abs_tol=tol) and math.isclose(a2, z1, abs_tol=tol)):
                    edges.append(edge)
        return edges

    # ==================== 体级边查找（双坐标参数） ====================

    def find_body_edges_at_x(self, bodys:BodyInput, x1, x2, tol=1e-3):
        """在实体中查找所有 X 坐标从 x1 到 x2 的边"""
        bodys=GeomConverter.to_bodies(bodys)
        edges = []
        for body in bodys:
            for face in body.GetFaces():
                edges.extend(self.find_edges_of_face_x(face, x1, x2, tol))
        return edges

    def find_body_edges_at_y(self, bodys:BodyInput, y1, y2, tol=1e-3):
        """在实体中查找所有 Y 坐标从 y1 到 y2 的边"""
        bodys=GeomConverter.to_bodies(bodys)
        edges = []
        for body in bodys:
            for face in body.GetFaces():
                edges.extend(self.find_edges_of_face_y(face, y1, y2, tol))
        return edges

    def find_body_edges_at_z(self, bodys:BodyInput, z1, z2, tol=1e-3):
        """在实体中查找所有 Z 坐标从 z1 到 z2 的边"""
        bodys=GeomConverter.to_bodies(bodys)
        edges = []
        for body in bodys:
            for face in body.GetFaces():
                edges.extend(self.find_edges_of_face_z(face, z1, z2, tol))
        return edges

    def find_torus_circle_edge(self, bodys: BodyInput, center:CoordInput, radius: float, tol: float = 1e-3) -> List[NXOpen.Edge]:
        """
        查找位于指定Z平面、拥有指定半径的圆形边。

        注意该函数存在隐患，请谨慎使用。后续可能修正

        :param bodys: 实体输入
        :param center_z: 局部坐标系中圆心所在的Z坐标
        :param radius: 圆的半径
        :return: 匹配的 NXOpen.Edge 列表
        """
        edges = []
        center=VectorUtils.to_vec3(center)
        bodies = GeomConverter.to_bodies(bodys)
        for body in bodies:
            for face in body.GetFaces():
                for edge in face.GetEdges():
                    pt1, pt2 = edge.GetVertices()
                    pt1=self.lcs.global_to_local(VectorUtils.to_vec3(pt1))
                    pt2=self.lcs.global_to_local(VectorUtils.to_vec3(pt2))
                    if math.isclose(pt1.distance(center), radius, abs_tol=tol) and math.isclose(pt2.distance(center), radius, abs_tol=tol):
                        edges.append(edge)
                    

                        
        return edges
    def find_torus_circle_edge_robust(self, bodys: BodyInput, center_z: float, radius: float, tol: float = 1e-3) -> List[NXOpen.Edge]:
        """
        稳健地查找位于指定Z平面、拥有指定半径的圆形边。
        通过检查边的几何类型（必须是圆弧/圆）及其几何属性（圆心、半径）进行查找。
        """
        edges_found = []
        bodies = GeomConverter.to_bodies(bodys)
        
        for body in bodies:
            for face in body.GetFaces():
                for edge in face.GetEdges():
                    
                    # 1. 尝试获取边的底层几何曲线
                    # ⚠️ 注意：这需要依赖 NX Open API 的具体实现细节，通常通过 Edge.GetCurve() 或 JournalIdentifier.Curve
                    # 我们假设 NXOpen.Edge 有一个方法可以获取底层 Curve 对象
                    try:
                        curve = edge.GetCurve() # 假设存在此方法
                    except AttributeError:
                        continue # 无法获取曲线，跳过

                    # 2. 检查曲线类型：必须是圆弧/圆
                    if curve is None or curve.Type != NXOpen.Curve.Type.Arc:
                        continue
                    
                    # 3. 获取圆弧/圆的属性
                    # 注意：这里需要根据实际 NXOpen.Arc 对象的属性来获取，以下是示例属性名
                    arc_center_global = curve.CenterPoint # NXOpen.Point3d
                    arc_radius = curve.Radius
                    arc_normal_global = curve.Normal # NXOpen.Vector3d
                    
                    # 4. 转换圆心到局部坐标系进行Z坐标检查
                    center_vec3 = VectorUtils.to_vec3(arc_center_global)
                    center_local = self.lcs.global_to_local(center_vec3)
                    
                    # 5. 检查 Z 坐标和半径是否匹配
                    # 检查圆心是否位于目标 Z 平面
                    is_on_plane = math.isclose(center_local.z, center_z, abs_tol=tol)
                    
                    # 检查圆的半径是否匹配
                    is_radius_match = math.isclose(arc_radius, radius, abs_tol=tol)
                    
                    # 【可选但推荐】检查圆的法线是否平行于 LCS 的 Z 轴
                    # 确保这是一个位于 XY 平面上的圆（圆环边通常是垂直于主轴的）
                    normal_vec3 = VectorUtils.to_vec3(arc_normal_global).normalized()
                    lcs_z_axis = self.lcs.z_axis.normalized()
                    # 点积接近 1 或 -1 表示平行
                    is_perpendicular_to_axis = math.isclose(abs(normal_vec3.dot(lcs_z_axis)), 1.0, abs_tol=tol)
                    
                    if is_on_plane and is_radius_match and is_perpendicular_to_axis:
                        edges_found.append(edge)
                        
        return edges_found
#边倒圆工具
class EdgeBlendTool(edge_tool):
    """Edge Blend 工具类，用于边倒圆操作"""
    def __init__(self, work_part=None,lcs: LCS = LCS()):
        super().__init__(work_part,lcs)
    def blend_edges(self, edges, radius):
        if not edges:
            info("没有找到需要处理的边！")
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

#斜倒角工具
class ChamferTool(edge_tool):
    """Chamfer 工具类，用于对边执行倒斜角操作"""
    
    def __init__(self, work_part=None,lcs: LCS = LCS()):
        super().__init__(work_part,lcs)


    def chamfer_edges(self, edges, distance1, distance2=None, angle_deg=None):
            if not edges:
                info("没有找到需要处理的边！")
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
