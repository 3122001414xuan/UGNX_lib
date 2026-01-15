import sys
import os
import NXOpen # 必须在最顶部导入 NXOpen，避免依赖问题
from .MyFeatureCreator import MyFeatureCreator
# 核心路径设置代码，精简为一行
# 向上走一级，到达根目录 D:\毕业设计\UGNX_lib
root_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))

# 添加到搜索路径
if root_dir not in sys.path:
    sys.path.append(root_dir)


from MyUGNX  import (
                     create_polygonal_prism,create_cylinder_combination,
                     create_cylindrical_prism,create_torus,
                     boolean_subtract,
                     boolean_union,
                     EdgeBlendTool,ChamferTool,CoordInput,VectorUtils,
                     Vec3,LCS
                     )

import NXOpen

config={"default":{
                "head_radius":12.5,
                "head_height": 4.0,
                "shaft_radius": 10.0,
                "shaft_length": 123.0,
                }
        }

class ReturnPinCreator(MyFeatureCreator):

    """
    球头塞（或双段圆柱组合体）创建器，继承自 MyFeatureCreator。
    由底段和顶段两个圆柱通过布尔加法组合而成。
    所有几何在指定 LCS 的局部坐标系中定义。
    """

    def __init__(
        self,
        model:str="default",
        base_features=None,      # ← 新增：基体
        lcs: LCS = LCS()  # ← 统一使用 LCS
    ):
        # 1. 调用父类构造函数，初始化 self.features 列表
        super().__init__()
        
        # 2. 初始化参数
        self.lcs = lcs  # ← 保存局部坐标系
        self.base_features = base_features
        self.model=config[model]
        self.head_radius=self.model["head_radius"]
        self.head_height=self.model["head_height"]
        self.shaft_radius=self.model["shaft_radius"]
        self.shaft_length=self.model["shaft_length"]
        # 3. NX 环境（可选）
        self.work_part = NXOpen.Session.GetSession().Parts.Work
    
    def set_height(self, total_height: float):
        self.shaft_length=total_height-self.model["head_height"]
        return self

    def create_hole(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """在基体上打导向孔（贯穿）"""
        if self.base_features is None:
            return

        center_local = VectorUtils.to_vec3(center)
        hole = create_cylinder_combination(
            upper_radius=self.shaft_radius+0.5,
            lower_radius=self.head_radius+0.5,
            upper_height=self.shaft_length,
            lower_height=self.head_height,
            center=center_local,
            lcs=self.lcs
        )
        boolean_subtract(self.base_features, [hole])

    def create(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        创建双段圆柱组合体（球头塞）：
        - 底段：较大半径，位于底部
        - 顶段：较小半径，叠在底段之上
        
        Args:
            center: 局部坐标系中底段底部的中心点（支持 tuple / list / Vec3）
            
        Returns:
            NXOpen.Features.Feature: 布尔合并后的组合特征
        """
        # 转换为中心点为局部 Vec3
        center_local = VectorUtils.to_vec3(center)
        # 先打孔
        self.create_hole(center=center_local)
        feature=create_cylinder_combination(
            upper_radius=self.shaft_radius,
            lower_radius=self.head_radius,
            upper_height=self.shaft_length,
            lower_height=self.head_height,
            center=center_local,
            lcs=self.lcs
        )
        # --- 4. 存储到父类特征列表 ---
        self.features.append(feature)

        return feature
