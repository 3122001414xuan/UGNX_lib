# linalg.py

import math
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class Vec3:
    x: float
    y: float
    z: float

    # ----------------------------------------------------
    # --- 向量基本操作 ---
    # ----------------------------------------------------

    def length(self) -> float:
        """返回向量的欧几里得长度（模）"""
        return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)
    def distance(self, other: "Vec3") -> float:
        """返回两个向量的欧几里得距离"""
        return math.sqrt((self.x - other.x) ** 2 + (self.y - other.y) ** 2 + (self.z - other.z) ** 2)
    def normalized(self, eps: float = 1e-8) -> "Vec3":
        """返回单位向量；若长度小于 eps，返回零向量"""
        l = self.length()
        if l < eps:
            return Vec3(0.0, 0.0, 0.0)
        return Vec3(self.x / l, self.y / l, self.z / l)

    def dot(self, other: "Vec3") -> float:
        """点积（标量积）"""
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other: "Vec3") -> "Vec3":
        """叉积（向量积），遵循右手定则"""
        return Vec3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )

    # ----------------------------------------------------
    # --- 运算符重载 ---
    # ----------------------------------------------------
    def __add__(self, other: "Vec3") -> "Vec3":
        if not isinstance(other, Vec3):
            return NotImplemented
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: "Vec3") -> "Vec3":
        if not isinstance(other, Vec3):
            return NotImplemented
        return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar: float) -> "Vec3":
        if not isinstance(scalar, (int, float)):
            return NotImplemented
        return Vec3(self.x * scalar, self.y * scalar, self.z * scalar)

    def __rmul__(self, scalar: float) -> "Vec3":
        return self.__mul__(scalar)

    def __truediv__(self, scalar: float) -> "Vec3":
        if not isinstance(scalar, (int, float)) or scalar == 0:
            return NotImplemented
        return Vec3(self.x / scalar, self.y / scalar, self.z / scalar)

    def __neg__(self) -> "Vec3":
        return Vec3(-self.x, -self.y, -self.z)
    def __eq__(self, other: "Vec3") -> bool:
        # 保持精确比较（用于哈希安全）
        if not isinstance(other, Vec3):
            return False
        return self.x == other.x and self.y == other.y and self.z == other.z

    def is_close(self, other: "Vec3", tol: float = 1e-9) -> bool:
        """用于几何意义上的‘相等’判断"""
        if not isinstance(other, Vec3):
            return False
        return (abs(self.x - other.x) <= tol and
                abs(self.y - other.y) <= tol and
                abs(self.z - other.z) <= tol)
    def __repr__(self) -> str:
        def _clean(val):
            return 0.0 if abs(val) < 1e-10 else val
        return f"Vec3(x={_clean(self.x)}, y={_clean(self.y)}, z={_clean(self.z)})"

def _rotate_vector_around_axis(v: Vec3, axis: Vec3, angle: float) -> Vec3:
    """
    使用罗德里格斯旋转公式 (Rodrigues' rotation formula) 
    将向量 v 绕单位向量 axis 旋转 angle 弧度。
    
    公式: v_rot = v*cosθ + (k × v)*sinθ + k*(k·v)*(1-cosθ)
    其中 k 是单位旋转轴。
    """
    k = axis.normalized()
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    dot_kv = k.dot(v)
    cross_kv = k.cross(v)

    term1 = v * cos_a
    term2 = cross_kv * sin_a
    term3 = k * (dot_kv * (1 - cos_a))

    return term1 + term2 + term3

@dataclass(frozen=True)
class LCS:
    """
    局部坐标系（Local Coordinate System），采用右手系。
    
    由原点和三个相互正交的单位轴向量定义：
      - x_axis: 局部 X 轴方向（右）
      - y_axis: 局部 Y 轴方向（上）
      - z_axis: 局部 Z 轴方向（前，通常为视线方向）
    """
    origin: Vec3 = Vec3(0.0, 0.0, 0.0)
    x_axis: Vec3 = Vec3(1.0, 0.0, 0.0)
    y_axis: Vec3 = Vec3(0.0, 1.0, 0.0)
    z_axis: Vec3 = Vec3(0.0, 0.0, 1.0)

    def __post_init__(self):
        """验证坐标系是否合法（单位向量 + 正交）"""
        eps = 1e-6
        assert abs(self.x_axis.length() - 1.0) < eps, "x_axis must be normalized"
        assert abs(self.y_axis.length() - 1.0) < eps, "y_axis must be normalized"  # 修复拼写
        assert abs(self.z_axis.length() - 1.0) < eps, "z_axis must be normalized"
        assert abs(self.x_axis.dot(self.y_axis)) < eps, "x_axis and y_axis must be orthogonal"
        assert abs(self.y_axis.dot(self.z_axis)) < eps, "y_axis and z_axis must be orthogonal"
        assert abs(self.z_axis.dot(self.x_axis)) < eps, "z_axis and x_axis must be orthogonal"

    @classmethod
    def from_x_and_z(cls, origin: Vec3, x_axis: Vec3, z_axis: Vec3) -> "LCS":
        """
        从原点、X 轴和 Z 轴方向构建坐标系。
        自动进行正交化和归一化，确保右手系。
        """
        x = x_axis.normalized()
        z = z_axis.normalized()
        y = z.cross(x).normalized()

        if y.length() < 1e-8:
            raise ValueError("x_axis and z_axis are parallel; cannot construct a valid coordinate system.")

        # 重新正交化以确保严格右手正交系
        x = y.cross(z).normalized()
        return cls(origin=origin, x_axis=x, y_axis=y, z_axis=z)

    @classmethod
    def from_origin_and_z(cls, origin: Vec3, z_direction: Vec3, up_hint: Optional[Vec3] = None) -> "LCS":
        """
        从原点和 Z 轴方向构建坐标系（常用于“look-at”场景）。
        
        参数:
            origin: 坐标系原点
            z_direction: 局部 Z 轴方向（如视线方向）
            up_hint: “上”方向提示（默认为世界 Y 轴）
        """
        z = z_direction.normalized()
        if up_hint is None:
            up_hint = Vec3(0.0, 1.0, 0.0)

        x = up_hint.cross(z).normalized()
        if x.length() < 1e-8:
            # up_hint 与 z 平行，尝试另一个参考方向
            x = Vec3(1.0, 0.0, 0.0).cross(z).normalized()
            if x.length() < 1e-8:
                x = Vec3(0.0, 0.0, 1.0).cross(z).normalized()
                if x.length() < 1e-8:
                    raise ValueError("Invalid z_direction: cannot determine a unique coordinate system.")

        y = z.cross(x).normalized()
        return cls(origin=origin, x_axis=x, y_axis=y, z_axis=z)

    def local_to_global(self, local_vec: Vec3) -> Vec3:
        """将局部坐标系中的点（或方向）转换到全局（世界）坐标系"""
        world_dir = (
            self.x_axis * local_vec.x +
            self.y_axis * local_vec.y +
            self.z_axis * local_vec.z
        )
        return self.origin + world_dir

    def global_to_local(self, global_vec: Vec3) -> Vec3:
        """将全局坐标系中的点转换到局部坐标系"""
        delta = global_vec - self.origin
        return Vec3(
            delta.dot(self.x_axis),
            delta.dot(self.y_axis),
            delta.dot(self.z_axis)
        )

    def local_direction_to_global(self, local_dir: Vec3) -> Vec3:
        """将局部方向向量转换为全局方向向量（无平移）"""
        return (
            self.x_axis * local_dir.x +
            self.y_axis * local_dir.y +
            self.z_axis * local_dir.z
        )


    def local_to_new_local(self, lcs: "LCS") -> "LCS":
        global_origin = self.local_to_global(lcs.origin)
        return LCS(
            origin=global_origin,
            x_axis=self.local_direction_to_global(lcs.x_axis),
            y_axis=self.local_direction_to_global(lcs.y_axis),
            z_axis=self.local_direction_to_global(lcs.z_axis)
        )
    def look_at(self, target: Vec3, up_hint: Optional[Vec3] = None) -> "LCS":
        """返回一个新坐标系，原点不变，Z 轴指向 target"""
        direction = (target - self.origin).normalized()
        return LCS.from_origin_and_z(self.origin, direction, up_hint)
  
    def rotate_around_axis(self, axis: Vec3, angle_radians: float) -> "LCS":
        """
        返回一个新的 LCS，它是由当前坐标系绕**全局坐标系**中的 `axis` 轴
        旋转 `angle_radians` 弧度后得到的。
        
        原点位置不变，仅方向改变。
        """
        new_x = _rotate_vector_around_axis(self.x_axis, axis, angle_radians)
        new_y = _rotate_vector_around_axis(self.y_axis, axis, angle_radians)
        new_z = _rotate_vector_around_axis(self.z_axis, axis, angle_radians)
        return LCS(origin=self.origin, x_axis=new_x, y_axis=new_y, z_axis=new_z)

    def rotate_x(self, angle_radians: float) -> "LCS":
        """
        返回一个新的 LCS，它是由当前坐标系绕**自身的局部 X 轴**旋转 `angle_radians` 弧度后得到的。
        这相当于 Roll 操作。
        """
        # 在局部坐标系中，X轴就是 (1,0,0)，但我们需要在全局空间中应用这个旋转。
        # 因此，旋转轴是 self.x_axis (全局方向)
        return self.rotate_around_axis(self.x_axis, angle_radians)

    def rotate_y(self, angle_radians: float) -> "LCS":
        """
        返回一个新的 LCS，它是由当前坐标系绕**自身的局部 Y 轴**旋转 `angle_radians` 弧度后得到的。
        这相当于 Pitch 操作。
        """
        return self.rotate_around_axis(self.y_axis, angle_radians)

    def rotate_z(self, angle_radians: float) -> "LCS":
        """
        返回一个新的 LCS，它是由当前坐标系绕**自身的局部 Z 轴**旋转 `angle_radians` 弧度后得到的。
        这相当于 Yaw 操作。
        """
        return self.rotate_around_axis(self.z_axis, angle_radians)
    def translate(self, offset: Vec3) -> "LCS":
        """沿全局方向平移原点"""
        return LCS(
            origin=self.origin + offset,
            x_axis=self.x_axis,
            y_axis=self.y_axis,
            z_axis=self.z_axis
        )
    def translate_to(self, point: Vec3) -> "LCS":
        """将原点移动到指定点"""
        return self.translate(point - self.origin)
    def __repr__(self) -> str:
        return (
            f"LCS(origin={self.origin}, "
            f"x={self.x_axis}, y={self.y_axis}, z={self.z_axis})"
        )
    
