import sys
import os
import NXOpen  # 必须在最顶部导入 NXOpen，避免依赖问题
from 零件库.MyFeatureCreator import MyFeatureCreator

# 向上走一级，到达根目录
root_dir = os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)
)
if root_dir not in sys.path:
    sys.path.append(root_dir)

from MyUGNX import (
    create_hollow_cylinder,
    create_cylindrical_prism,
    boolean_union,
    boolean_subtract,
    CoordInput,
    VectorUtils,
    Vec3,
    LCS,)

# ---------------- 配置参数 ----------------
config = {
    "2730": {
        "upper_radius": 20.0,   # 上段外径（固定）
        "upper_height": 8.0,    # 上段高度（固定）
        "lower_radius": 17.5,   # 下段外径(固定)
        "lower_height": 31.0,   # 可变参数，总高度=A板高度
        "inner_radius": 12.5,   # 内孔半径（固定）
    },
    "2525": {
        "upper_radius": 20.0,
        "upper_height": 8.0,
        "lower_radius": 17.5,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 12.5,
    },
    "2527": {
        "upper_radius": 20.0,
        "upper_height": 8.0,
        "lower_radius": 17.5,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 12.5,
    },
    "2530": {
        "upper_radius": 20.0,
        "upper_height": 8.0,
        "lower_radius": 17.5,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 12.5,
    },
    "2535": {
        "upper_radius": 20.0,
        "upper_height": 8.0,
        "lower_radius": 17.5,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 12.5,
    },
    "2540": {
        "upper_radius": 20.0,
        "upper_height": 8.0,
        "lower_radius": 17.5,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 12.5,
    },
    "2735": {
        "upper_radius": 20.0,
        "upper_height": 8.0,
        "lower_radius": 17.5,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 12.5,
    },
    "2740": {
        "upper_radius": 20.0,
        "upper_height": 8.0,
        "lower_radius": 17.5,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 12.5,
    },
    "3030": {
        "upper_radius": 23.5,
        "upper_height": 10.0,
        "lower_radius": 21.0,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 15.0,
    },
    "3035": {
        "upper_radius": 23.5,
        "upper_height":10.0,
        "lower_radius": 21.0,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 15.0,
    },
    "3040": {
        "upper_radius": 23.5,
        "upper_height": 10.0,
        "lower_radius": 21.0,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 15.0,
    },
    "3535": {
        "upper_radius": 23.5,
        "upper_height": 10.0,
        "lower_radius": 21.0,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 15.0,
    },
    "3540": {
        "upper_radius": 23.5,
        "upper_height": 10.0,
        "lower_radius": 21.0,
        "lower_height": 31.0,#可变参数，总高度为A板高度
        "inner_radius": 15.0,
    },

}


class GuideBushCreator(MyFeatureCreator):
    """
    导套创建器（Guide Bush Creator）

    结构：
    - 下段空心圆柱
    - 上段空心圆柱
    两段共用内径，通过布尔加法组合而成。
    所有几何在指定 LCS 的局部坐标系中定义。
    """

    def __init__(
        self,
        str: str = "2730",          # 型号
        total_height: float = 100.0,
        base_features=None,         # 用于打安装孔的基体
        lcs: LCS = LCS(),
    ):
        super().__init__()

        self.lcs = lcs
        self.base_features = base_features
        self.model = config[str]
        self.total_height = total_height

        # 由总高度反算下段高度（与导柱 / 回针一致）
        self.model["lower_height"] = (
            total_height - self.model["upper_height"]
        )

        self.work_part = NXOpen.Session.GetSession().Parts.Work

    # -------------------------------------------------
    def create_hole(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        在基体上打导套安装孔（贯穿）
        """
        if self.base_features is None:
            return

        center_local = VectorUtils.to_vec3(center)

        # 下段孔
        hole_lower = create_cylindrical_prism(
            radius=self.model["lower_radius"] + 1.0,
            height=self.model["lower_height"],
            center=center_local,
            lcs=self.lcs,
        )

        # 上段孔
        upper_center_local = Vec3(
            center_local.x,
            center_local.y,
            center_local.z + self.model["lower_height"],
        )
        hole_upper = create_cylindrical_prism(
            radius=self.model["upper_radius"] + 1.0,
            height=self.model["upper_height"],
            center=upper_center_local,
            lcs=self.lcs,
        )

        hole = boolean_union(hole_lower, hole_upper)
        boolean_subtract(self.base_features, [hole])

    # -------------------------------------------------
    def create(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        创建导套实体：
        - 下段空心圆柱
        - 上段空心圆柱

        Args:
            center: 下段底部中心（局部坐标系）

        Returns:
            NXOpen.Features.Feature
        """
        center_local = VectorUtils.to_vec3(center)

        # 先打安装孔
        self.create_hole(center=center_local)

        # 下段导套
        lower_cyl = create_hollow_cylinder(
            outer_radius=self.model["lower_radius"],
            inner_radius=self.model["inner_radius"],
            height=self.model["lower_height"],
            center=center_local,
            lcs=self.lcs,
        )

        # 上段导套
        upper_center_local = Vec3(
            center_local.x,
            center_local.y,
            center_local.z + self.model["lower_height"],
        )
        upper_cyl = create_hollow_cylinder(
            outer_radius=self.model["upper_radius"],
            inner_radius=self.model["inner_radius"],
            height=self.model["upper_height"],
            center=upper_center_local,
            lcs=self.lcs,
        )

        # 合并
        guide_bush_feature = boolean_union(lower_cyl, upper_cyl)

        self.features.append(guide_bush_feature)
        return guide_bush_feature
