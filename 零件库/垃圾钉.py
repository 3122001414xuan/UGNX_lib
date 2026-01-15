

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
                     create_polygonal_prism,create_conical_frustum,
                     create_cylindrical_prism,create_cylinder_combination,
                     boolean_subtract,
                     boolean_union,
                     EdgeBlendTool,ChamferTool,CoordInput,VectorUtils,
                     Vec3,LCS,color_faces,get_difference_faces
                     )

import NXOpen


class GarbagePinCreator(MyFeatureCreator):
    """
    垃圾钉创建器（继承自 MyFeatureCreator）
    由带六角孔的销体和外围空心大套筒组成。
    所有几何以 销体底部圆柱的底面中心 为 (x,y,z) 基准。
    """

    def __init__(
        self,
        # === 销体参数 ===
        pin_frustum_bottom_radius: float = 3.0,
        pin_frustum_top_radius: float = 6.0,
        pin_frustum_height: float = 3.6,
        pin_hex_radius: float = 2.3094,
        pin_hex_height: float = 3.0,
        pin_cylinder_radius: float = 3.0,
        pin_cylinder_height: float = 10.0,
        pin_chamfer_distance: float = 0.5,

        # === 套筒参数 ===
        sleeve_outer_radius: float = 10.0,
        sleeve_height: float = 5.0,
        sleeve_inner_frustum_bottom_radius: float = 3.25,
        sleeve_inner_frustum_top_radius: float = 7.1,
        sleeve_inner_frustum_height: float = 3.85,
        sleeve_chamfer_distance: float = 0.5,

        base_features=None,
        lcs: LCS = LCS()
    ):
        super().__init__()
        # ... [参数赋值不变] ...
        self.pin_frustum_bottom_radius = pin_frustum_bottom_radius
        self.pin_frustum_top_radius = pin_frustum_top_radius
        self.pin_frustum_height = pin_frustum_height
        self.pin_hex_radius = pin_hex_radius
        self.pin_hex_height = pin_hex_height
        self.pin_cylinder_radius = pin_cylinder_radius
        self.pin_cylinder_height = pin_cylinder_height
        self.pin_chamfer_distance = pin_chamfer_distance

        self.sleeve_outer_radius = sleeve_outer_radius
        self.sleeve_height = sleeve_height
        self.sleeve_inner_frustum_bottom_radius = sleeve_inner_frustum_bottom_radius
        self.sleeve_inner_frustum_top_radius = sleeve_inner_frustum_top_radius
        self.sleeve_inner_frustum_height = sleeve_inner_frustum_height
        self.sleeve_chamfer_distance = sleeve_chamfer_distance

        self.base_features = base_features
        self.lcs = lcs
        self.work_part = NXOpen.Session.GetSession().Parts.Work

    def create_hole(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """在基体上打安装孔（贯穿孔）"""
        if self.base_features is None:
            return

        feature=create_cylinder_combination(
            upper_radius=self.sleeve_outer_radius+0.5,
            upper_height=self.sleeve_height,
            lower_radius=self.pin_cylinder_radius+0.5,
            lower_height=self.pin_cylinder_height,
            center=center,
            lcs=self.lcs
        )
        boolean_subtract(self.base_features,[feature])

    def _create_pin(self, center: CoordInput = (0.0, 0.0, 0.0)) -> NXOpen.Features.Feature:
        """创建内部的销体（底面在 center.z）"""
        center_local = VectorUtils.to_vec3(center)

        # 1. 下部圆柱：底面在 center.z，顶面在 center.z + pin_cylinder_height
        cyl_center = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=center_local.z
        )
        cylinder_feat = create_cylindrical_prism(
            radius=self.pin_cylinder_radius,
            height=self.pin_cylinder_height,
            center=cyl_center,
            lcs=self.lcs
        )

        # 2. 对圆柱底部倒角（Z = center.z）
        chamfer = ChamferTool(work_part=self.work_part,lcs=self.lcs)
        bottom_edges = chamfer.find_body_edges_at_z(
            bodys=cylinder_feat,
            z1=center_local.z,
            z2=center_local.z
        )
        chamfer.chamfer_edges(bottom_edges, distance1=self.pin_chamfer_distance)

        # 3. 上部圆台：底面紧贴圆柱顶面（Z = center.z + pin_cylinder_height）
        frustum_bottom_z = center_local.z + self.pin_cylinder_height
        frustum_center = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=frustum_bottom_z 
        )
        frustum_feat = create_conical_frustum(
            bottom_radius=self.pin_frustum_bottom_radius,
            top_radius=self.pin_frustum_top_radius,
            height=self.pin_frustum_height,
            center=frustum_center,
            lcs=self.lcs
        )

        # 4. 六角孔：从圆台顶面向下打 pin_hex_height 深
        hex_top_z = frustum_bottom_z + self.pin_frustum_height  # = center.z + pin_cyl_h + frustum_h
        hex_bottom_z = hex_top_z - self.pin_hex_height
        hex_center = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=hex_bottom_z
        )
        hex_tool_feat = create_polygonal_prism(
            radius=self.pin_hex_radius,
            height=self.pin_hex_height,
            num_sides=6,
            center=hex_center,
            lcs=self.lcs
        )

        # 5. 布尔减法得到带孔圆台
        hollow_frustum = boolean_subtract(target_feature=frustum_feat, tool_feature=hex_tool_feat)

        # 6. 合并销体
        complete_pin = boolean_union(target_feature=cylinder_feat, tool_feature=hollow_frustum)
        color_faces(complete_pin, color_index=10)

        return complete_pin

    def _create_sleeve(self, center: CoordInput = (0.0, 0.0, 0.0)) -> NXOpen.Features.Feature:
        """创建外部套筒（底面与圆台底面平齐）"""
        center_local = VectorUtils.to_vec3(center)

        # 套筒底面 Z = 圆台底面 Z = center.z + pin_cylinder_height-0.2
        #不完全对齐，与圆台底面错开0.2mm
        sleeve_bottom_z = center_local.z + self.pin_cylinder_height-0.2
        sleeve_center = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=sleeve_bottom_z
        )
        outer_tube = create_cylindrical_prism(
            radius=self.sleeve_outer_radius,
            height=self.sleeve_height,
            center=sleeve_center,
            lcs=self.lcs
        )

        # 倒角：上下边缘
        chamfer = ChamferTool(work_part=self.work_part,lcs=self.lcs)
        top_z = sleeve_bottom_z + self.sleeve_height
        bottom_z = sleeve_bottom_z
        top_edges = chamfer.find_body_edges_at_z(outer_tube, top_z, top_z)
        bottom_edges = chamfer.find_body_edges_at_z(outer_tube, bottom_z, bottom_z)
        chamfer.chamfer_edges(top_edges + bottom_edges, distance1=self.sleeve_chamfer_distance)

        # 内部锥形孔：顶面与套筒顶面平齐
        inner_frustum_top_z = top_z
        inner_frustum_bottom_z = inner_frustum_top_z - self.sleeve_inner_frustum_height
        inner_frustum_center = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=inner_frustum_bottom_z
        )
        inner_frustum_hole = create_conical_frustum(
            bottom_radius=self.sleeve_inner_frustum_bottom_radius,
            top_radius=self.sleeve_inner_frustum_top_radius,
            height=self.sleeve_inner_frustum_height,
            center=inner_frustum_center,
            lcs=self.lcs
        )

        # 底部圆柱孔：填充锥孔下方到套筒底面
        bottom_hole_height = self.sleeve_height - self.sleeve_inner_frustum_height
        if bottom_hole_height > 0:
            bottom_hole_center = Vec3(
                x=center_local.x,
                y=center_local.y,
                z=sleeve_bottom_z 
            )
            bottom_hole = create_cylindrical_prism(
                radius=self.sleeve_inner_frustum_bottom_radius,
                height=bottom_hole_height,
                center=bottom_hole_center,
                lcs=self.lcs
            )
            # 先减锥孔，再减底孔
            outer_tube = boolean_subtract(outer_tube, inner_frustum_hole)
            outer_tube = boolean_subtract(outer_tube, bottom_hole)
        else:
            outer_tube = boolean_subtract(outer_tube, inner_frustum_hole)

        color_faces(outer_tube, color_index=5)
        return outer_tube

    def create(self, center: CoordInput = (0.0, 0.0, 0.0)):
        center_local = VectorUtils.to_vec3(center)
        self.create_hole(center_local)
        pin_feat = self._create_pin(center_local)
        sleeve_feat = self._create_sleeve(center_local)
        complete_pin = boolean_union(pin_feat, sleeve_feat)
        self.features.append(complete_pin)
        return complete_pin

#垃圾钉组件
def create_garbage_pin_assembly():
    """
    使用 MyUGNX 组件完整构建垃圾钉组件：
    1. 带六角孔的中心销（圆柱，非圆台）
    2. 外围空心大套筒
    """
    # 圆台底面中心在 (0, 0, 20)，因此整体 Z 范围是 [20, 40]
    frustum_feat = create_conical_frustum(
        bottom_radius=3.0,
        top_radius=6.0,
        height=3.6,
        center=NXOpen.Point3d(0.0, 0.0, 10.0)
    )

    # 六棱柱工具体：底面中心在 Z=19，高度22 → Z范围 [19, 41]，完全覆盖圆台
    hex_tool_feat = create_polygonal_prism(
        radius=2.3094,          # 外接圆半径 = 20
        height=3.0,
        num_sides=6,
        center=NXOpen.Point3d(0.0, 0.0, 10.0+3.6-3.0)  # 底面在 Z=19
    )

    # 布尔减法：圆台 - 六棱柱
    hollow_pin = boolean_subtract(
        target_feature=frustum_feat,
        tool_feature=hex_tool_feat
    )

    # 创建圆柱体销
    frustum_feat2 = create_cylindrical_prism(
        radius=3.0,
        height=10.0,
        center=NXOpen.Point3d(0.0, 0.0, 0.0)
    )
    chamfer = ChamferTool()
    chamfer.chamfer_edges(chamfer.find_body_edges_at_z(frustum_feat2.GetBodies()[0], 0.0,0.0), distance1=0.5)
    # 合并销和带孔圆台
    complete_pin = boolean_union(
        target_feature=hollow_pin,
        tool_feature=frustum_feat2
    )
    #灰色上色
    color_faces(complete_pin, color_index=10)  # 给中心销上色

    #外筒套
    buttom_z=10.0+4.8-5.0
    hollow_tube = create_cylindrical_prism(
        radius=10.0,
        height=5.0,
        center=NXOpen.Point3d(0.0, 0.0, buttom_z)
    )
    
    edges = chamfer.find_body_edges_at_z(hollow_tube.GetBodies()[0],buttom_z , buttom_z)+chamfer.find_body_edges_at_z(hollow_tube.GetBodies()[0], buttom_z+5.0, buttom_z+5.0)
    chamfer.chamfer_edges(edges, distance1=0.5)
    inner_hole = create_conical_frustum(
        bottom_radius=3.25,
        top_radius=7.1,
        height=3.85,
        center=NXOpen.Point3d(0.0, 0.0, buttom_z+5.0-3.85)
    )
    buttom_hole = create_cylindrical_prism(
        radius=3.25,
        height=5.0-3.85,
        center=NXOpen.Point3d(0.0, 0.0, buttom_z)
    )
    hollow_tube = boolean_subtract(
        target_feature=hollow_tube,
        tool_feature=inner_hole
    )
    hollow_tube = boolean_subtract(
        target_feature=hollow_tube,
        tool_feature=buttom_hole
    )
    #蓝色上色
    color_faces(hollow_tube, color_index=5)  # 给外筒


# ... 如果有主执行函数，也可以保留，由 loader 调用
if __name__ == '__main__':
    create_garbage_pin_assembly()
