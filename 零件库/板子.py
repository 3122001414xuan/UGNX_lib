import sys
import os
import NXOpen 

# 核心路径设置
root_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
if root_dir not in sys.path:
    sys.path.append(root_dir)

from .MyFeatureCreator import MyFeatureCreator
from MyUGNX import (
    create_cylindrical_prism,create_box,
    boolean_subtract,color_faces,
    CoordInput,
    VectorUtils,
    Vec3,
    LCS,
    info
)

config={"default":{
                "outer_radius":15.0,
                "outer_height": 80.0,
                "inner_radius": 4.0,
                "inner_height": 18.0,
                }
        }




class PlateCreator(MyFeatureCreator):
    def __init__(
        self,
        name: str,
        width_x: float,
        width_y: float,
        height: float,
        lcs: LCS = None              # ← 新增 LCS
    ):
        self.name = name
        self.width_x = width_x
        self.width_y = width_y
        self.height = height
        self.lcs = lcs or LCS()
        self.feature = None

    def create(self,center: CoordInput=(0.0,0.0,0.0)):
        """创建板件几何体，并进行上色。"""
        center =VectorUtils.to_vec3(center)
        plate_body = create_box(
            self.width_x, self.width_y, self.height,
            center=center,
            lcs=self.lcs
        )
        self.feature = plate_body
        return plate_body