import NXOpen
import math
# 假设导入路径正确
from .curve import MyCurve 
from typing import List, Union, Tuple
from ..nx_linalg import * # 导入 Vec3, VectorUtils 和 CoordInput 等

class MyPolygon:
    """
    简单多边形类，用于管理多边形的点和边。
    所有点以 **局部坐标 (Vec3)** 存储，创建时转换到全局 NX 坐标。
    """

    def __init__(self, work_part=None, name: str = "Polygon", lcs: LCS = LCS()):
        if work_part is None:
            session = NXOpen.Session.GetSession()
            work_part = session.Parts.Work
        self.work_part = work_part
        self.name = name
        self.lcs = lcs
        self.points:List[Vec3]=[]  # 存储局部坐标点
        self.edges: List[NXOpen.Line] = []
        self.is_visible = True
        self.number_of_sides = 0

    def add_point(self, point: CoordInput):
        """添加一个局部坐标点"""
        point_vec3 = VectorUtils.to_vec3(point)
        self.points.append(point_vec3)
        self.number_of_sides += 1

    def create(self):
        """根据局部点创建全局 NX 线段"""
        if self.number_of_sides < 2:
            return

        curve=MyCurve(work_part=self.work_part,lcs=self.lcs)
        for i in range(self.number_of_sides):
            start_local = self.points[i]
            end_local = self.points[(i + 1) % self.number_of_sides]
            line=curve.create_line(start_local, end_local)
            self.edges.append(line)

    def show(self, visible: bool = True):
        if self.is_visible == visible:
            return
        self.is_visible = visible
        for edge in self.edges:
            if visible:
                edge.Unblank()
            else:
                edge.Blank()

    def get_visibility(self) -> bool:
        return self.is_visible

    def get_points(self) -> List[Vec3]:
        """返回局部坐标点列表"""
        return self.points
    def get_global_points(self) -> List[Vec3]:
        """返回全局坐标点列表"""
        return [self.lcs.local_to_global(point) for point in self.points]
     
    def offset(self, offset_value:Vec3=Vec3(0.0,0.0,0.0)) -> "MyPolygon": 
        polygon = MyPolygon(work_part=self.work_part,lcs=self.lcs)
        for point in self.points:
            polygon.add_point(point+offset_value)
        return polygon

class PolygonCreator:
    """
    多边形创建器，支持在指定 LCS 下生成规则多边形。
    """

    def __init__(self, work_part=None, lcs: LCS = LCS()):
        if work_part is None:
            session = NXOpen.Session.GetSession()
            work_part = session.Parts.Work
        self.work_part = work_part
        self.lcs = lcs

    def create_regular_polygon(self, radius: float, sides: int, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        在 LCS 的 XY 平面上创建正多边形。
        :param radius: 外接圆半径
        :param sides: 边数 (>=3)
        :param center: 局部坐标系中的中心点 (默认原点)
        """
        if sides < 3:
            raise ValueError("Number of sides must be >= 3")

        center_local = VectorUtils.to_vec3(center)
        polygon = MyPolygon(self.work_part, f"RegularPolygon_{sides}Sides", lcs=self.lcs)

        # 在局部 XY 平面生成顶点（相对于 center_local）
        for i in range(sides):
            angle = 2 * math.pi * i / sides
            local_offset = Vec3(
                radius * math.cos(angle),
                radius * math.sin(angle),
                0.0
            )
            vertex_local = center_local + local_offset
            polygon.add_point(vertex_local)

        polygon.create()
        return polygon

    def create_rectangle(self, x_width: float, y_width: float, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        在 LCS 的 XY 平面上创建矩形。
        :param x_width: X 方向宽度
        :param y_width: Y 方向高度
        :param center: 局部坐标系中的中心点
        """
        center_local = VectorUtils.to_vec3(center)
        half_x = x_width / 2.0
        half_y = y_width / 2.0

        # 四个角点（局部坐标，相对于 center）
        corners_local = [
            Vec3(-half_x, -half_y, 0.0),
            Vec3( half_x, -half_y, 0.0),
            Vec3( half_x,  half_y, 0.0),
            Vec3(-half_x,  half_y, 0.0),
        ]

        polygon = MyPolygon(self.work_part, "Rectangle", lcs=self.lcs)
        for corner in corners_local:
            polygon.add_point(center_local + corner)

        polygon.create()
        return polygon