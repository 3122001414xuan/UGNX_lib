
# MyUGNX/math/vector.py
# 注1：该代码为面向NXopen的接口
# 注2：使用纯数学模型 linalg.Vec3 作为计算核心

import NXOpen
import math
from .linalg import Vec3 # 从 linalg.py 导入 Vec3
from typing import Union, List, Tuple
# 定义一个类型别名，用于更清晰地表示我们支持的输入
CoordInput = Union[Vec3, Tuple[float, float, float], List[float],NXOpen.Point3d,NXOpen.Vector3d]

class VectorUtils:
    """只提供类型转换服务，不提供任何计算功能"""

    EPS = 1e-6
    
    @staticmethod
    def to_vec3(coord_input: CoordInput) -> Vec3:
        """ 统一将所有支持的坐标输入类型转换为内部标准 Vec3 类型。"""
        
        # 1. Vec3 类型：直接返回
        if isinstance(coord_input, Vec3):
            return coord_input
            
        # 2. Python 列表或元组 (x, y, z)
        elif isinstance(coord_input, (list, tuple)) and len(coord_input) == 3:
            return Vec3(coord_input[0], coord_input[1], coord_input[2])
            
        # 3. NXOpen.Point3d
        elif isinstance(coord_input, NXOpen.Point3d):
            return Vec3(coord_input.X, coord_input.Y, coord_input.Z)
            
        # 4. NXOpen.Vector3d
        elif isinstance(coord_input, NXOpen.Vector3d):
            return Vec3(coord_input.X, coord_input.Y, coord_input.Z)
            
        else:
            raise TypeError(f"Invalid coordinate input type. Expected CoordInput, got {type(coord_input)}")

    @staticmethod
    def from_vec3_to_nx_vector(v: Vec3) -> NXOpen.Vector3d:
        """ 将 Vec3 转换为 NXOpen.Vector3d """
        return NXOpen.Vector3d(v.x, v.y, v.z)
        
    @staticmethod
    def from_vec3_to_nx_point(v: Vec3) -> NXOpen.Point3d:
        """ 将 Vec3 转换为 NXOpen.Point3d """
        return NXOpen.Point3d(v.x, v.y, v.z) 