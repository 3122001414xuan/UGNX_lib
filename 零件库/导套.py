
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
                     create_hollow_cylinder,
                     create_cylindrical_prism,
                     boolean_union,boolean_subtract,
                     EdgeBlendTool,CoordInput,VectorUtils,
                     Vec3,LCS
                     )

config={
    "default":{
        "upper_radius": 20.0,#固定参数
        "upper_height": 8.0,#固定参数
        "lower_radius": 17.5,#固定参数
        "lower_height": 31.0,
        "inner_radius": 12.5,#固定参数
    }
}


class GuideBushCreator(MyFeatureCreator):

    """
    导套创建器（继承自 MyFeatureCreator）
    由上下两段空心圆柱通过布尔加法组合而成。
    所有几何在指定 LCS 的局部坐标系中定义。
    """

    def __init__(
        self,
        model:str="default",#模型型号
        base_features=None,      # ← 新增：用于打孔的基体
        lcs: LCS = LCS()
    ):
        super().__init__()
        self.model=config[model]
        self.upper_radius = self.model["upper_radius"]
        self.upper_height = self.model["upper_height"]
        self.lower_radius = self.model["lower_radius"]
        self.lower_height = self.model["lower_height"]
        self.inner_radius = self.model["inner_radius"]
        self.base_features = base_features  # ← 保存基体
        self.lcs = lcs
        self.work_part = NXOpen.Session.GetSession().Parts.Work
    def set_height(self,total_height: float = 100.0):
        self.total_height=total_height
        self.lower_height=total_height-self.upper_height
        return self
    def create_hole(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """在基体上打安装孔（贯穿孔，直径 = inner_radius）"""
        if self.base_features is None:
            return

        center_local = VectorUtils.to_vec3(center)
        hole1 = create_cylindrical_prism(
            radius=self.lower_radius+1.0,
            height=self.lower_height,
            center=center_local,
            lcs=self.lcs
        )
        upper_center_local = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=center_local.z + self.lower_height
        )
        hole2 = create_cylindrical_prism(
            radius=self.upper_radius+1.0,
            height=self.upper_height,
            center=upper_center_local,
            lcs=self.lcs
        )
        hole=boolean_union(hole1,hole2)
        boolean_subtract(self.base_features, [hole])

    def create(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        创建限位柱：下段 + 上段空心圆柱（共用内径）
        
        Args:
            center: 局部坐标系中下段底部的中心点（支持 tuple/list/Vec3）
            
        Returns:
            NXOpen.Features.Feature: 布尔合并后的限位柱特征
        """
        # 将输入转换为局部 Vec3
        center_local = VectorUtils.to_vec3(center)
        self.create_hole(center=center_local)
        # --- 1. 创建下段空心圆柱 ---
        lower_cyl = create_hollow_cylinder(
            outer_radius=self.lower_radius,
            inner_radius=self.inner_radius,
            height=self.lower_height,
            center=center_local,
            lcs=self.lcs
        )

        # --- 2. 创建上段空心圆柱（位于下段顶部）---
        upper_center_local = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=center_local.z + self.lower_height
        )
        upper_cyl = create_hollow_cylinder(
            outer_radius=self.upper_radius,
            inner_radius=self.inner_radius,
            height=self.upper_height,
            center=upper_center_local,
            lcs=self.lcs
        )

        # --- 3. 布尔加法合并 ---
        limit_post_feature = boolean_union(lower_cyl, upper_cyl)

        # --- 4. 存储到父类特征列表 ---
        self.features.append(limit_post_feature)

        return limit_post_feature
#限位柱组件
def create_limit_post():
    work_part = NXOpen.Session.GetSession().Parts.Work
    """创建限位柱模型"""
    # 下段空心圆柱
    lower_cyl = create_hollow_cylinder(
        outer_radius=17.5,   
        inner_radius=12.5,
        height=31.0,
        center=NXOpen.Point3d(0.0, 0.0, 0.0)
    )

    # 上段空心圆柱（顶端衔接）
    upper_center = NXOpen.Point3d(0.0, 0.0, 31.0)
    upper_cyl = create_hollow_cylinder(
        outer_radius=20.0,   
        inner_radius=12.5,
        height=8.0,
        center=upper_center
    )

    # 组合两个空心圆柱（布尔加法）
    component = boolean_union(lower_cyl, upper_cyl)

    return component

