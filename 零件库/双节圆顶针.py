import sys
import os
import NXOpen 
from typing import Dict, Any, List

# 核心路径设置 (保持不变)
root_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
if root_dir not in sys.path:
    sys.path.append(root_dir)

from .MyFeatureCreator import MyFeatureCreator
from MyUGNX import (
    create_conical_frustum,
    create_cylindrical_prism,
    boolean_union,
    CoordInput,
    VectorUtils,
    Vec3,
    LCS,
    info
)

class TaperedEjectorPinCreator(MyFeatureCreator):
    """
    【比例驱动】双节圆顶针创建器。
    仅通过底部半径、顶部半径和总高，按照1:5:1:4的比例计算几何尺寸。
    """

    # 四个部分的比例总和：底部圆柱2 : 底部圆柱1 : 圆台 : 顶部圆柱=1 : 20.5 : 0.5 : 18
    TOTAL_RATIO = 40
    
    # 按照底部圆柱 : 中间圆柱 : 圆台 : 顶部圆柱 的比例
    RATIOS = {
        "base_cyl": 1.0,
        "mid_cyl": 20.5,
        "frustum": 0.5,
        "top_cyl": 18
    }

    def __init__(
        self,
        bottom_radius: float = 2.0,     # 底部圆柱半径 (R_base)
        top_radius: float = 1.0,        # 顶段圆柱半径 (R_top)
        total_height: float = 22.0,     # 总高度
        lcs: LCS = LCS()
    ):
        super().__init__()
        self.R_base = bottom_radius
        self.R_top = top_radius
        self.H_total = total_height
        self.lcs = lcs
        self.work_part = NXOpen.Session.GetSession().Parts.Work
        
        # 1. 自动计算中间圆柱半径
        # 中间圆柱半径取上下圆柱半径的中间值
        self.R_mid = (self.R_base + self.R_top) / 2.0 
        
        # 2. 自动计算所有高度
        base_unit_h = self.H_total / self.TOTAL_RATIO

        self.H_base = self.RATIOS["base_cyl"] * base_unit_h
        self.H_mid = self.RATIOS["mid_cyl"] * base_unit_h
        self.H_frustum = self.RATIOS["frustum"] * base_unit_h
        self.H_top = self.RATIOS["top_cyl"] * base_unit_h

        # 3. 构造参数字典（用于 Log 和调试）
        self.params = {
            # 底段圆柱
            "base_cyl": {"radius": self.R_base, "height": self.H_base},
            # 中段圆柱
            "mid_cyl": {"radius": self.R_mid, "height": self.H_mid},
            # 圆台 (连接 R_mid 和 R_top)
            "frustum": {"bottom_r": self.R_mid, "top_r": self.R_top, "height": self.H_frustum},
            # 顶段圆柱
            "top_cyl": {"radius": self.R_top, "height": self.H_top},
        }
        
        info(f"顶针尺寸计算完成: R_mid={self.R_mid:.3f}, H_base={self.H_base:.3f}, H_mid={self.H_mid:.3f}, H_frustum={self.H_frustum:.3f}, H_top={self.H_top:.3f}")

    def create(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        创建完整的双节圆顶针
        :param center: 整个零件的基准原点 (对应 底段圆柱的底面中心)
        """
        base_center = VectorUtils.to_vec3(center)
        info("开始创建双节圆顶针...")
        
        feature_list = []
        current_z = base_center.z # 跟踪当前堆叠高度（底段圆柱的底面）

        # --- 1. 创建底段圆柱 (Base Cylinder) ---
        p_b = self.params["base_cyl"]
        base_cyl_feat = create_cylindrical_prism(
            radius=p_b["radius"],
            height=p_b["height"],
            center=base_center,
            lcs=self.lcs
        )
        feature_list.append(base_cyl_feat)
        current_z += p_b["height"]
        
        # --- 2. 创建中段圆柱 (Mid Cylinder) ---
        p_m = self.params["mid_cyl"]
        mid_cyl_center = base_center + Vec3(0.0, 0.0, current_z)
        mid_cyl_feat = create_cylindrical_prism(
            radius=p_m["radius"],
            height=p_m["height"],
            center=mid_cyl_center,
            lcs=self.lcs
        )
        feature_list.append(mid_cyl_feat)
        current_z += p_m["height"]
        
        # --- 3. 创建圆台 (Frustum) ---
        p_f = self.params["frustum"]
        frustum_center = base_center + Vec3(0.0, 0.0, current_z)

        frustum_feat = create_conical_frustum(
            bottom_radius=p_f["bottom_r"],
            top_radius=p_f["top_r"],
            height=p_f["height"],
            center=frustum_center, # 圆台底面中心 (局部坐标)
            lcs=self.lcs
        )
        feature_list.append(frustum_feat)
        current_z += p_f["height"]
        
        # --- 4. 创建顶段圆柱 (Top Cylinder) ---
        p_t = self.params["top_cyl"]
        top_cyl_center = base_center + Vec3(0.0, 0.0, current_z)

        top_cyl_feat = create_cylindrical_prism(
            radius=p_t["radius"],
            height=p_t["height"],
            center=top_cyl_center,
            lcs=self.lcs
        )
        feature_list.append(top_cyl_feat)
        current_z += p_t["height"]

        # --- 5. 合并所有特征 ---
        final_feature = feature_list[0]
        if len(feature_list) > 1:
            final_feature = boolean_union(
                target_feature=feature_list[0],
                tool_feature=feature_list[1:]
            )

        self.features.append(final_feature)
        info("双节圆顶针合并完成")
        # 
        return final_feature

# ============================================================================
# 测试执行代码
# ============================================================================
def main():
    # 示例参数：
    # 底部半径 R_base = 4.0
    # 顶部半径 R_top = 2.0
    # 总高 H_total = 22.0
    # 预期计算结果：
    # R_mid = (4.0 + 2.0) / 2 = 3.0
    # 基准高度 = 22.0 / 11.0 = 2.0
    # H_base = 1 * 2.0 = 2.0
    # H_mid = 5 * 2.0 = 10.0
    # H_frustum = 1 * 2.0 = 2.0
    # H_top = 4 * 2.0 = 8.0
    
    creator = TaperedEjectorPinCreator(
        bottom_radius=4.0,
        top_radius=2.0,
        total_height=22.0
    )
    
    # 在 (10, 10, 10) 处创建
    creator.create(center=(10.0, 10.0, 10.0))

if __name__ == "__main__":
    main()
