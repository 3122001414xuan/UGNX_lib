import NXOpen

from ..nx_linalg import *
import math


PI = math.pi  # 推荐直接用 math.pi，或保留常量（但下面代码用 math.pi）

class MyCurve:
    """ 
    简单曲线类，支持在局部坐标系 (LCS) 中创建几何图形。
    公共方法支持使用 CoordInput 作为坐标输入。
    """
    
    def __init__(self, work_part=None, name="Curve", lcs: LCS = LCS()):
        if work_part is None:
            session = NXOpen.Session.GetSession()
            work_part = session.Parts.Work
            
        self.work_part = work_part
        self.name = name
        self.lcs = lcs

    def create_line(self, start_point: CoordInput, end_point: CoordInput):
        """在局部坐标系中创建直线曲线。"""
        vec3_start = VectorUtils.to_vec3(start_point)
        vec3_end = VectorUtils.to_vec3(end_point)
        
        global_start = self.lcs.local_to_global(vec3_start)
        global_end = self.lcs.local_to_global(vec3_end)

        nx_start = VectorUtils.from_vec3_to_nx_point(global_start)
        nx_end = VectorUtils.from_vec3_to_nx_point(global_end)
        
        line = self.work_part.Curves.CreateLine(nx_start, nx_end)
        return line

    def create_circle(self, radius: float, center: CoordInput = (0.0, 0.0, 0.0)):
        """在 MyCurve 实例的 LCS 的 XY 平面上创建圆曲线。"""
        center_vec3 = VectorUtils.to_vec3(center)
        global_center = self.lcs.local_to_global(center_vec3)     
        arc = self.work_part.Curves.CreateArc(
            VectorUtils.from_vec3_to_nx_point(global_center),
            VectorUtils.from_vec3_to_nx_vector(self.lcs.x_axis),
            VectorUtils.from_vec3_to_nx_vector(self.lcs.y_axis),
            radius,
            0.0,
            2 * math.pi
        )
        return arc
    
    def create_arc_by_angles(
        self,
        radius: float,
        start_angle: float,
        end_angle: float,
        center: CoordInput = (0.0, 0.0, 0.0)
    ):
        """
        在 MyCurve 实例的 LCS 的 XY 平面上，通过圆心、半径和起止角度创建圆弧。
        
        :param radius: 弧的半径
        :param start_angle: 起始角度（弧度，从 LCS 的 X 轴正方向逆时针测量）
        :param end_angle: 终止角度（弧度）
        :param center: 局部坐标系中的中心点，默认为原点 (0, 0, 0)
        :return: NXOpen.Arc 对象
        """
        center_vec3 = VectorUtils.to_vec3(center)
        global_center = self.lcs.local_to_global(center_vec3)

        arc = self.work_part.Curves.CreateArc(
            VectorUtils.from_vec3_to_nx_point(global_center),
            VectorUtils.from_vec3_to_nx_vector(self.lcs.x_axis),
            VectorUtils.from_vec3_to_nx_vector(self.lcs.y_axis),
            radius,
            start_angle,
            end_angle
        )
        return arc

    def create_arc_by_points(
        self,
        point1: CoordInput,
        point2: CoordInput,
        point3: CoordInput
    ):
        """
        通过三个点（在局部坐标系 LCS 中定义）创建空间圆弧。
        自动计算圆心、平面、起止角，并调用 NX Open 的 CreateArc。
        
        :param point1: 起始点（LCS 坐标）
        :param point2: 中间点（LCS 坐标）
        :param point3: 终止点（LCS 坐标）
        :return: NXOpen.Arc 对象
        """
        # 1. 转为 Vec3 并转换到全局坐标（NX API 使用全局坐标）
        p1_local = VectorUtils.to_vec3(point1)
        p2_local = VectorUtils.to_vec3(point2)
        p3_local = VectorUtils.to_vec3(point3)

        p1 = self.lcs.local_to_global(p1_local)
        p2 = self.lcs.local_to_global(p2_local)
        p3 = self.lcs.local_to_global(p3_local)

        # 2. 向量 a = p2 - p1, b = p3 - p1
        a = p2 - p1
        b = p3 - p1

        # 3. 法向 n = a × b
        n = a.cross(b)
        n_len = n.length()
        if n_len < 1e-12:
            raise ValueError("三点共线，无法创建圆弧")

        n = n.normalized()

        # 4. 计算外接圆圆心（向量公式）
        # 参考：https://en.wikipedia.org/wiki/Circumcircle#Circumcenter_coordinates
        a_sq = a.dot(a)
        b_sq = b.dot(b)
        a_cross_b = a.cross(b)
        denom = 2 * (a_cross_b.length() ** 2)
        if abs(denom) < 1e-12:
            raise ValueError("三点共线（数值误差）")

        # 圆心 = p1 + ( (|a|^2 * b - |b|^2 * a) × n ) / denom
        term = (a_sq * b - b_sq * a).cross(n)
        center = p1 + term / denom

        radius = (p1 - center).length()
        if radius < 1e-12:
            raise ValueError("半径过小，三点过于接近")

        # 5. 构建圆平面的局部坐标系（用于 CreateArc）
        # X 轴：从圆心指向起点
        x_dir = (p1 - center).normalized()
        # Y 轴：n × x_dir （确保右手系：x × y = z = n）
        y_dir = n.cross(x_dir).normalized()

        # 6. 计算起始角（0）和终止角（相对于 x_dir）
        # 向量从圆心到终点
        v_end = p3 - center
        # 投影到 xy 平面（即用 x_dir, y_dir 作为基）
        cos_theta = v_end.dot(x_dir) / radius
        sin_theta = v_end.dot(y_dir) / radius
        end_angle = math.atan2(sin_theta, cos_theta)
        start_angle = 0.0

        # 7. 确保中间点在弧段上（判断是否需要走长弧）
        v_mid = p2 - center
        cos_mid = v_mid.dot(x_dir) / radius
        sin_mid = v_mid.dot(y_dir) / radius
        mid_angle = math.atan2(sin_mid, cos_mid)

        # 归一化到 [0, 2π)
        def norm_angle(a):
            while a < 0:
                a += 2 * math.pi
            while a >= 2 * math.pi:
                a -= 2 * math.pi
            return a

        end_n = norm_angle(end_angle)
        mid_n = norm_angle(mid_angle)

        # 如果 mid 不在 [0, end_n]（逆时针），则走顺时针（end_angle -= 2π）
        if not (0 <= mid_n <= end_n):
            # 检查是否跨越 0
            if end_n < 1e-6:  # 几乎是 0 或 2π
                end_n = 2 * math.pi
            if not (0 <= mid_n <= end_n):
                end_angle -= 2 * math.pi

        # 8. 调用 NX Open CreateArc
        nx_center = VectorUtils.from_vec3_to_nx_point(center)
        nx_x = VectorUtils.from_vec3_to_nx_vector(x_dir)
        nx_y = VectorUtils.from_vec3_to_nx_vector(y_dir)

        arc = self.work_part.Curves.CreateArc(
            nx_center,
            nx_x,
            nx_y,
            radius,
            start_angle,
            end_angle
        )
        return arc
    def create_ellipse(self, x_width: float, y_width: float, center: CoordInput = (0.0, 0.0, 0.0)):
        """在 MyCurve 实例的 LCS 的 XY 平面上创建椭圆曲线。"""
        center_vec3 = VectorUtils.to_vec3(center)
        global_center = self.lcs.local_to_global(center_vec3)
        ellipse = self.work_part.Curves.CreateEllipse(
            VectorUtils.from_vec3_to_nx_point(global_center),
            VectorUtils.from_vec3_to_nx_vector(self.lcs.x_axis),
            VectorUtils.from_vec3_to_nx_vector(self.lcs.y_axis),
            x_width,
            y_width,
            0.0,
            2 * math.pi
        )
        return ellipse

    def create_axis(self, point_start: Vec3, point_end: Vec3,hide_line=True):
        """通过局部起点和终点创建 NXOpen.Axis 对象"""
        global_start = self.lcs.local_to_global(point_start)
        global_end = self.lcs.local_to_global(point_end)

        axis_line = self.work_part.Curves.CreateLine(
            VectorUtils.from_vec3_to_nx_point(global_start),
            VectorUtils.from_vec3_to_nx_point(global_end)
        )
        
        direction = self.work_part.Directions.CreateDirection(
            axis_line,
            NXOpen.Sense.Forward,
            NXOpen.SmartObject.UpdateOption.WithinModeling
        )
        axis = self.work_part.Axes.CreateAxis(
            NXOpen.Point.Null, 
            direction,
            NXOpen.SmartObject.UpdateOption.WithinModeling
        )
        axis.Evaluate()    # 更新
        if hide_line: 
            axis_line.Blank()# 隐藏临时线 
        return axis 

    def create_X_axis(self, base_point: CoordInput = (0.0, 0.0, 0.0),hide_line=True):
        """创建一个沿 LCS X 轴正方向的坐标轴"""
        base_vec3 = VectorUtils.to_vec3(base_point)
        axis_start = base_vec3
        axis_end = base_vec3 + Vec3(100.0, 0.0, 0.0)
        return self.create_axis(axis_start, axis_end,hide_line)
    
    def create_Y_axis(self, base_point: CoordInput = (0.0, 0.0, 0.0),hide_line=True):
        """创建一个沿 LCS Y 轴正方向的坐标轴"""
        base_vec3 = VectorUtils.to_vec3(base_point)
        axis_start = base_vec3
        axis_end = base_vec3 + Vec3(0.0, 100.0, 0.0)
        return self.create_axis(axis_start, axis_end,hide_line)
    
    def create_Z_axis(self, base_point: CoordInput = (0.0, 0.0, 0.0),hide_line=True):
        """创建一个沿 LCS Z 轴正方向的坐标轴"""
        base_vec3 = VectorUtils.to_vec3(base_point)
        axis_start = base_vec3
        axis_end = base_vec3 + Vec3(0.0, 0.0, 100.0)
        return self.create_axis(axis_start, axis_end,hide_line)

    def create_lcs(self):
        self.create_X_axis(hide_line=False)
        self.create_Y_axis(hide_line=False)
        self.create_Z_axis(hide_line=False)
        
    def create_point(self, pt: CoordInput):
        """创建一个点对象（可用于辅助定位）"""
        pt_vec3 = VectorUtils.to_vec3(pt)
        global_pt = self.lcs.local_to_global(pt_vec3)
        point_obj = self.work_part.Points.CreatePoint(VectorUtils.from_vec3_to_nx_point(global_pt))
        point_obj.SetVisibility(True)
        return point_obj

