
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
from .内六角螺丝 import ScrewCreator

class LimitPostCreator(MyFeatureCreator):
    """
    限位柱创建器（继承自 MyFeatureCreator）
    由上下两段空心圆柱通过布尔加法组合而成。
    所有几何在指定 LCS 的局部坐标系中定义。
    """

    def __init__(
        self,
        outter_radius: float=12.5,
        outter_height: float=20.0,
        upper_hole_radius: float=5.5,
        upper_hole_height: float=7.0,
        lower_hole_radius: float=3.5,
        lower_hole_height: float=13.0,

        base_features=None,      # ← 新增：用于打孔的基体
        lcs: LCS = LCS()
    ):
        super().__init__()
        self.outter_radius = outter_radius
        self.outter_height = outter_height
        self.upper_hole_radius = upper_hole_radius
        self.upper_hole_height = upper_hole_height
        self.lower_hole_radius = lower_hole_radius
        self.lower_hole_height = lower_hole_height
        self.base_features = base_features  # ← 保存基体
        self.lcs = lcs
        self.work_part = NXOpen.Session.GetSession().Parts.Work

    def create_hole(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """在基体上打安装孔（贯穿孔，直径 = inner_radius）"""
        if self.base_features is None:
            return

        center_local = VectorUtils.to_vec3(center)
        hole = create_cylindrical_prism(
            radius=self.outter_radius+0.5,
            height=self.outter_height,
            center=center_local,
            lcs=self.lcs
        )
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
        # self.create_hole(center=center_local)
        feature=create_cylindrical_prism(
            radius=self.outter_radius,
            height=self.outter_height,
            center=center_local,
            lcs=self.lcs
        )
        tool=EdgeBlendTool(work_part=self.work_part,lcs=self.lcs)
        edges=tool.find_body_edges_at_z(bodys=feature, z1=center_local.z+self.outter_height, z2=center_local.z+self.outter_height)+tool.find_body_edges_at_z(bodys=feature, z1=center_local.z, z2=center_local.z)
        tool.blend_edges(edges, 1.0)
        lower_cyl =  create_cylindrical_prism(
            radius=self.lower_hole_radius,
            height=self.lower_hole_height,
            center=center_local,
            lcs=self.lcs
        )
        upper_cyl =  create_cylindrical_prism(
            radius=self.upper_hole_radius,
            height=self.upper_hole_height,
            center=Vec3(
                x=center_local.x,
                y=center_local.y,
                z=center_local.z + self.lower_hole_height
            ),
            lcs=self.lcs
        )
        feature=boolean_subtract(target_feature=feature,tool_feature=[lower_cyl,upper_cyl])
        ScrewCreator(head_radius=self.upper_hole_radius,
                     head_height=self.upper_hole_height,
                     shaft_radius=self.lower_hole_radius,
                     shaft_length=self.lower_hole_height*3/2,
                     thread_length=self.lower_hole_height,
                    base_features=self.base_features,
                    lcs=self.lcs).create(center=center_local-Vec3(0.0,0.0,self.lower_hole_height/2))
        # --- 4. 存储到父类特征列表 ---
        self.features.append(feature)

        return feature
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

# create_limit_post()