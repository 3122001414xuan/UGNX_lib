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
                     create_polygonal_prism,
                     create_cylindrical_prism,
                     boolean_subtract,
                     boolean_union,
                     EdgeBlendTool,CoordInput,VectorUtils,
                     Vec3,LCS
                     )

import NXOpen

# ejector_pin_config.py


EJECTOR_PIN_CONFIG = {
    "default": {
        "head_radius": 6.0 / 2,   # 杯头直径 6 → 半径 3.0
        "head_height": 4.0,
        "shaft_radius": 1.0 / 2,  # 杆径 1.0 → 半径 0.5
        "shaft_length": 100.0,
    },
    "1": {
        "head_radius": 6.0 / 2,   # 杯头直径 6 → 半径 3.0
        "head_height": 4.0,
        "shaft_radius": 1.0 / 2,  # 杆径 1.0 → 半径 0.5
        "shaft_height": 100.0,
    },
    "1.2": {
        "head_radius": 6.0 / 2,
        "head_height": 4.0,
        "shaft_radius": 1.2 / 2,
        "shaft_height": 100.0,
    },
    "1.5": {
        "head_radius": 6.0 / 2,
        "head_height": 4.0,
        "shaft_radius": 1.5 / 2,
        "shaft_height": 100.0,
    },
    "1.8": {
        "head_radius": 6.0 / 2,
        "head_height": 4.0,
        "shaft_radius": 1.8 / 2,
        "shaft_height": 100.0,
    },
    "2": {
        "head_radius": 6.0 / 2,
        "head_height": 4.0,
        "shaft_radius": 2.0 / 2,
        "shaft_height": 100.0,
    },
    "2.5": {
        "head_radius": 6.0 / 2,
        "head_height": 4.0,
        "shaft_radius": 2.5 / 2,
        "shaft_height": 100.0,
    },
    "3": {
        "head_radius": 6.0 / 2,
        "head_height": 4.0,
        "shaft_radius": 3.0 / 2,
        "shaft_height": 100.0,
    },
    "3.5": {
        "head_radius": 7.0 / 2,
        "head_height": 4.0,
        "shaft_radius": 3.5 / 2,
        "shaft_height": 100.0,
    },
    "4": {
        "head_radius": 8.0 / 2,
        "head_height": 5.0,
        "shaft_radius": 4.0 / 2,
        "shaft_height": 100.0,
    },
    "4.5": {
        "head_radius": 8.0 / 2,
        "head_height": 5.0,
        "shaft_radius": 4.5 / 2,
        "shaft_height": 100.0,
    },
    "5": {
        "head_radius": 8.0 / 2,
        "head_height": 5.0,
        "shaft_radius": 5.0 / 2,
        "shaft_height": 100.0,
    },
    "6": {
        "head_radius": 10.0 / 2,
        "head_height": 6.0,
        "shaft_radius": 6.0 / 2,
        "shaft_height": 100.0,
    },
    "7": {
        "head_radius": 11.0 / 2,
        "head_height": 6.0,
        "shaft_radius": 7.0 / 2,
        "shaft_height": 100.0,
    },
    "8": {
        "head_radius": 13.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 8.0 / 2,
        "shaft_height": 100.0,
    },
    "9": {
        "head_radius": 14.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 9.0 / 2,
        "shaft_height": 100.0,
    },
    "10": {
        "head_radius": 15.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 10.0 / 2,
        "shaft_height": 100.0,
    },
    "11": {
        "head_radius": 16.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 11.0 / 2,
        "shaft_height": 100.0,
    },
    "12": {
        "head_radius": 17.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 12.0 / 2,
        "shaft_height": 100.0,
    },
    "14": {
        "head_radius": 19.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 14.0 / 2,
        "shaft_height": 100.0,
    },
    "15": {
        "head_radius": 20.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 15.0 / 2,
        "shaft_height": 100.0,
    },
    "16": {
        "head_radius": 21.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 16.0 / 2,
        "shaft_height": 100.0,
    },
    "20": {
        "head_radius": 25.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 20.0 / 2,
        "shaft_height": 100.0,
    },
    "25": {
        "head_radius": 30.0 / 2,
        "head_height": 8.0,
        "shaft_radius": 25.0 / 2,
        "shaft_height": 100.0,
    }
}


class SphericalCapCreator(MyFeatureCreator):
    """
    球头塞（或双段圆柱组合体）创建器，继承自 MyFeatureCreator。
    由底段和顶段两个圆柱通过布尔加法组合而成。
    所有几何在指定 LCS 的局部坐标系中定义。
    """

    def __init__(
        self,
        model:str="default",#模型型号
        base_features=None,      # ← 新增：基体
        lcs: LCS = LCS()  # ← 统一使用 LCS
    ):
        # 1. 调用父类构造函数，初始化 self.features 列表
        super().__init__()
        self.model=EJECTOR_PIN_CONFIG[model]
        # 2. 初始化参数
        self.head_radius = self.model["head_radius"]
        self.head_height = self.model["head_height"]
        self.shaft_radius = self.model["shaft_radius"]
        self.shaft_height = self.model["shaft_height"]
        self.lcs = lcs  # ← 保存局部坐标系
        self.base_features = base_features
        # 3. NX 环境（可选）
        self.work_part = NXOpen.Session.GetSession().Parts.Work
    def set_height(self,toatl_height: float = 100.0):
        self.shaft_height=toatl_height-self.model["head_height"]
        return self

    def create_hole(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """在基体上打导向孔（贯穿）"""
        if self.base_features is None:
            return

        center_local = VectorUtils.to_vec3(center)
        hole1 = create_cylindrical_prism(
            radius=self.head_radius+1.0,
            height=self.head_height,
            center=center_local,
            lcs=self.lcs
        )
        top_center_local = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=center_local.z + self.head_height
        )
        hole2 = create_cylindrical_prism(
            radius=self.shaft_radius+1.0,
            height=self.shaft_height,
            center=top_center_local,
            lcs=self.lcs
        )
        boolean_subtract(self.base_features, [hole1,hole2])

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
        # --- 1. 创建底段圆柱 ---
        bottom_feature = create_cylindrical_prism(
            radius=self.head_radius,
            height=self.head_height,
            center=center_local,
            lcs=self.lcs
        )

        # --- 2. 创建顶段圆柱（位于底段顶部）---
        top_center_local = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=center_local.z + self.head_height
        )
        top_feature = create_cylindrical_prism(
            radius=self.shaft_radius,
            height=self.shaft_height,
            center=top_center_local,
            lcs=self.lcs
        )

        # --- 3. 布尔加法合并 ---
        final_feature = boolean_union(bottom_feature, top_feature)

        # --- 4. 存储到父类特征列表 ---
        self.features.append(final_feature)

        return final_feature
