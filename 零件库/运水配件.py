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
    create_polygonal_prism,
    boolean_union,
    boolean_subtract,
    color_faces,
    CoordInput,
    VectorUtils,
    Vec3,
    LCS,
    info
)

class WaterFittingCreator(MyFeatureCreator):
    """
    运水配件装配体创建器
    包含：中心轴、六角固定块、多层带凸台圆盘。
    """

    def __init__(self, lcs: LCS = LCS(), base_features=None):
        super().__init__()
        self.lcs = lcs
        self.base_features = base_features
        self.work_part = NXOpen.Session.GetSession().Parts.Work

    def _create_hex_unit(self, center_local: Vec3, radius: float, height: float, hole_radius: float):
        """
        创建带通孔的六边形体 (辅助内部方法)
        """
        # 1. 创建实心六棱柱
        hex_prism = create_polygonal_prism(
            radius=radius,
            height=height,
            num_sides=6,
            center=center_local, # 这里 center 指底面中心
            lcs=self.lcs
        )
        
        # 2. 创建通孔工具体
        hole_tool = create_cylindrical_prism(
            radius=hole_radius,
            height=height + 2.0, # 稍微加长确保贯穿
            center=center_local - Vec3(0,0,1.0),
            lcs=self.lcs
        )

        # 3. 布尔减
        hex_body = boolean_subtract(hex_prism, hole_tool)
        color_faces(hex_body, color_index=6)
        return hex_body

    def _create_disk_unit(self, bottom_center_local: Vec3, 
                          d_disk: float, h_disk: float, 
                          d_boss: float, h_boss: float, 
                          r_hole: float, color_idx: int):
        """
        创建带凸台和通孔的圆盘零件 (辅助内部方法)
        """
        # 1. 创建底部大圆盘
        disk = create_cylindrical_prism(
            radius=d_disk / 2.0,
            height=h_disk,
            center=bottom_center_local,
            lcs=self.lcs
        )

        # 2. 创建顶部小凸台
        boss_center = bottom_center_local + Vec3(0.0, 0.0, h_disk)
        boss = create_cylindrical_prism(
            radius=d_boss / 2.0,
            height=h_boss,
            center=boss_center,
            lcs=self.lcs
        )

        # 3. 合并实体
        main_body = boolean_union(disk, boss)

        # 4. 挖通孔
        total_height = h_disk + h_boss
        hole_tool = create_cylindrical_prism(
            radius=r_hole,
            height=total_height + 2.0,
            center=bottom_center_local - Vec3(0,0,1.0),
            lcs=self.lcs
        )
        final_part = boolean_subtract(main_body, hole_tool)

        # 5. 上色
        if final_part:
            color_faces(final_part, color_index=color_idx)
        
        return final_part

    def create(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        创建完整的运水配件装配
        :param center: 整个装配的基准原点 (对应原代码中的 Z=0 平面)
        """
        origin = VectorUtils.to_vec3(center)
        info("开始创建运水配件...")

        # === 1. 创建红色主轴圆柱 ===
        # 原逻辑：Z=20, Height=265.6
        shaft_start_z = 20.0
        shaft_center = origin + Vec3(0.0, 0.0, shaft_start_z)
        
        shaft = create_cylindrical_prism(
            radius=4.0,
            height=265.6,
            center=shaft_center,
            lcs=self.lcs
        )
        color_faces(shaft, color_index=186) # 186 = Red in generic NX palette
        self.features.append(shaft)

        # === 2. 创建底部六边形体 ===
        # 原逻辑：center=(0,0, 10.60 + 4.0/2) -> 底面 Z = 10.60
        hex1_z = 10.60
        hex1 = self._create_hex_unit(
            center_local=origin + Vec3(0.0, 0.0, hex1_z),
            radius=8.1797,
            height=4.0,
            hole_radius=4.0
        )
        self.features.append(hex1)

        # === 3. 创建底部圆盘 (Azure) ===
        # 原逻辑：Z=0.0
        disk1 = self._create_disk_unit(
            bottom_center_local=origin + Vec3(0.0, 0.0, 0.0),
            d_disk=13.8, h_disk=2.0,
            d_boss=11.0, h_boss=0.90,
            r_hole=4.0, color_idx=98 # 6 = Cyan/Azure
        )
        self.features.append(disk1)

        # === 4. 创建中部圆盘 (Gold) ===
        # 原逻辑：Z=2.90
        disk2 = self._create_disk_unit(
            bottom_center_local=origin + Vec3(0.0, 0.0, 2.90),
            d_disk=11.40, h_disk=3.0,
            d_boss=14.0,  h_boss=17.1, # 4.7+4.0+8.4
            r_hole=4.0, color_idx=6 # 86 = Gold/Yellowish
        )
        self.features.append(disk2)

        # === 5. 创建顶部圆盘 (Gold - 对称件) ===
        # 原逻辑：Z=274.6
        disk3 = self._create_disk_unit(
            bottom_center_local=origin + Vec3(0.0, 0.0, 274.6),
            d_disk=14.0, h_disk=17.1, # 注意：原代码这里似乎参数反转或逻辑不同，这里按原逻辑参数传入
            d_boss=11.4, h_boss=3.0,  # 只有3.0的凸台
            r_hole=4.0, color_idx=6 
        )
        self.features.append(disk3)

        # === 6. 创建顶部六边形体 ===
        # 原逻辑：center Z=283.0 -> 高度4.0 -> 底面 Z = 283.0 - 2.0 = 281.0 
        # (注：原代码 create_hex_body 传入的是几何中心，create_polygonal_prism 库函数通常使用底面中心)
        # 校正：原代码 base_z = cz - height/2 = 283 - 2 = 281
        hex2_z = 281.0
        hex2 = self._create_hex_unit(
            center_local=origin + Vec3(0.0, 0.0, hex2_z),
            radius=8.1797,
            height=4.0,
            hole_radius=4.0
        )
        self.features.append(hex2)

        # === 7. 创建最顶部圆盘 (Azure) ===
        # 原逻辑：Z=294.7
        disk4 = self._create_disk_unit(
            bottom_center_local=origin + Vec3(0.0, 0.0, 294.7),
            d_disk=11.4, h_disk=2.0,
            d_boss=14.0, h_boss=0.90,
            r_hole=4.0, color_idx=98 
        )
        self.features.append(disk4)

        info("运水配件创建完成")
        return self.features[0] # 返回主特征之一