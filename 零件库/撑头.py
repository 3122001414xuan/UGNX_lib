import sys
import os
import NXOpen 

# 核心路径设置
root_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
if root_dir not in sys.path:
    sys.path.append(root_dir)

from .MyFeatureCreator import MyFeatureCreator
from MyUGNX import (
    create_cylindrical_prism,
    boolean_subtract,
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

class SupportHeadCreator(MyFeatureCreator):
    """
    撑头（Support Head）创建器
    几何特征：一个长圆柱体，在末端（Top）有一个指定深度的同心盲孔。
    """

    def __init__(
        self,
        lcs: LCS = LCS(),
        base_features=None
    ):
        """
        初始化撑头参数
        :param outer_diameter: 外径
        :param inner_diameter: 内径（孔径）
        :param total_height: 总高度
        :param hole_depth: 顶部盲孔的深度
        :param lcs: 局部坐标系 (Z轴为圆柱轴向)
        """
        super().__init__()
        self.lcs = lcs
        self.base_features = base_features
        self.work_part = NXOpen.Session.GetSession().Parts.Work
        self.model=config["default"]

    def init(self,model:str):
        self.model=config[model]
        pass
    
    def create_hole(self, center: CoordInput = (0.0, 0.0, 0.0)):
        center_vec = VectorUtils.to_vec3(center)
        hole=create_cylindrical_prism(
            radius=self.model["outer_radius"]+0.5,
            height=self.model["outer_height"],
            center=center_vec,
            lcs=self.lcs
        )
        boolean_subtract(self.base_features, [hole])
        pass
    
    def create(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        创建撑头
        :param center: 撑头底面中心点 (局部坐标)
        """
        center_vec = VectorUtils.to_vec3(center)
        info("开始创建撑头...")

        self.create_hole(center)
        # 1. 创建主体实心圆柱 (从底面 center 向上生长 total_height)
        outer_body = create_cylindrical_prism(
            radius=self.model["outer_radius"],
            height=self.model["outer_height"],
            center=center_vec,
            lcs=self.lcs
        )

        # 2. 创建孔的刀具圆柱
        # 逻辑：孔位于圆柱顶端，因此刀具底面 Z = 总高度 - 孔深
        # 注意：为了保证布尔运算顶面干净，通常刀具高度可以略微增加，或者让刀具起点稍微高一点？
        # 使用 create_cylindrical_prism 库函数，我们精确对齐即可，NX 通常能处理共面。
        # 如果需要更稳健，可以计算 epsilon，但此处保持几何精确性。
        hole_start_z = self.model["outer_height"] - self.model["inner_height"]
        hole_center = center_vec + Vec3(0.0, 0.0, hole_start_z)

        inner_tool = create_cylindrical_prism(
            radius=self.model["inner_radius"],
            height=self.model["inner_height"],
            center=hole_center,
            lcs=self.lcs
        )

        # 3. 布尔减运算
        final_feature = boolean_subtract(
            target_feature=outer_body,
            tool_feature=[inner_tool]
        )
        
        # 将结果存入 features 列表
        self.features.append(final_feature)
        info("撑头创建完成")
        return final_feature

