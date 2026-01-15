import sys
import os
from typing import List
import NXOpen # 必须在最顶部导入 NXOpen，避免依赖问题
from .MyFeatureCreator import MyFeatureCreator
# 核心路径设置代码，精简为一行
# 向上走一级，到达根目录 D:\毕业设计\UGNX_lib
root_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))

# 添加到搜索路径
if root_dir not in sys.path:
    sys.path.append(root_dir)


from MyUGNX  import (
                     create_sphere,create_conical_frustum,create_cylinder_combination,
                     create_cylindrical_prism,
                     boolean_subtract,
                     boolean_union,
                     EdgeBlendTool,ChamferTool,CoordInput,VectorUtils,
                     Vec3,LCS,color_faces,get_difference_faces,
                     info
                     )

import NXOpen


# ==================== 重写的核心方法 ====================
def create_complete_assembly(config= None):
    """
    使用高级库函数创建完整的装配模型。
    所有几何体的 'center' 均指底面中心。
    """
    if config is None:
        config = get_default_config_v2() # 使用新配置

    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    chamfer_tool = ChamferTool(work_part)

    info("=" * 50)
    info("开始使用高级库创建装配模型")
    info("=" * 50)

    # === 1. 解析配置 ===
    first_cyl_cfg = config["first_cylinder"]
    sphere_cfg = config["sphere"]
    second_cyl_cfg = config["second_cylinder"]
    frustum_cfg = config["frustum"]
    tol_cfg = config["tolerances"]

    # 计算关键Z坐标 (全部基于底面中心)
    # 第一个圆柱体底面
    first_cyl_bottom_z = first_cyl_cfg["position"][2]
    # 第一个圆柱体顶面
    first_cyl_top_z = first_cyl_bottom_z + first_cyl_cfg["height"]
    # 球心Z坐标
    sphere_center_z = first_cyl_bottom_z + sphere_cfg["center_offset_from_first_cyl_bottom"]

    # === 2. 创建第一个圆柱体 ===
    info("1. 创建第一个圆柱体...")
    first_cyl_center = Vec3(
        x=first_cyl_cfg["position"][0],
        y=first_cyl_cfg["position"][1],
        z=first_cyl_bottom_z # 底面中心
    )
    first_cyl_feat = create_cylindrical_prism(
        radius=first_cyl_cfg["radius"],
        height=first_cyl_cfg["height"],
        center=first_cyl_center,
        lcs=LCS() # 使用全局坐标系
    )
    info("第一个圆柱体创建成功")

    # === 3. 对第一个圆柱体进行倒角 ===
    info("2. 对第一个圆柱体进行倒角...")
    top_edges, bottom_edges = chamfer_tool.find_cylinder_top_bottom_edges(
        first_cyl_feat.GetBodies()[0],
        radius=first_cyl_cfg["radius"],
        center_x=first_cyl_center.x,
        center_y=first_cyl_center.y,
        tol=tol_cfg["selection"]
    )
    if top_edges:
        chamfer_tool.chamfer_edges(top_edges, first_cyl_cfg["chamfer_distance"], first_cyl_cfg["chamfer_angle"])
        info("倒角完成")
    else:
        info("未找到需要倒角的边")

    # === 4. 创建球体并执行布尔减 ===
    info("3. 创建球体并执行布尔减...")
    sphere_feat = create_sphere(
        radius=sphere_cfg["radius"],
        center=(first_cyl_center.x, first_cyl_center.y, sphere_center_z),
        lcs=LCS()
    )
    info("球体创建成功")

    info("3.1 从第一个圆柱体中减去球体...")
    subtracted_cyl_feat = boolean_subtract(
        work_part,
        target_feature=first_cyl_feat,
        tool_features=[sphere_feat],
        tolerance=tol_cfg["boolean"]
    )
    if subtracted_cyl_feat:
        info("圆柱体减去球体成功")
    else:
        info("圆柱体减去球体失败")
        subtracted_cyl_feat = first_cyl_feat # 回退

    # === 5. 创建第二个（底）圆柱体 ===
    info("4. 创建第二个（底）圆柱体...")
    # 第二个圆柱体的底面中心与第一个圆柱体的底面中心相同
    second_cyl_center = Vec3(
        x=first_cyl_center.x,
        y=first_cyl_center.y,
        z=first_cyl_bottom_z # 底面中心
    )
    second_cyl_feat = create_cylindrical_prism(
        radius=second_cyl_cfg["radius"],
        height=second_cyl_cfg["height"],
        center=second_cyl_center,
        lcs=LCS()
    )
    info("第二个圆柱体创建成功")

    # === 6. 合并两个圆柱体 ===
    info("5. 合并两个圆柱体...")
    united_body_feat = boolean_union(
        work_part,
        target_feature=subtracted_cyl_feat,
        tool_features=[second_cyl_feat],
        tolerance=tol_cfg["boolean"]
    )
    if united_body_feat:
        info("合并成功")
    else:
        info("合并失败")
        united_body_feat = subtracted_cyl_feat # 回退

    # === 7. 创建圆台 ===
    info("6. 创建圆台...")
    # 圆台的底面中心位于第二个圆柱体的底面中心
    frustum_center = Vec3(
        x=first_cyl_center.x,
        y=first_cyl_center.y,
        z=first_cyl_bottom_z # 底面中心
    )
    frustum_feat = create_conical_frustum(
        bottom_radius=frustum_cfg["bottom_radius"],
        top_radius=frustum_cfg["top_radius"],
        height=frustum_cfg["height"],
        center=frustum_center,
        lcs=LCS()
    )
    info("圆台创建成功")

    # === 8. 执行最终布尔减 ===
    info("7. 执行布尔减运算：从合并体中减去圆台...")
    final_feat = boolean_subtract(
        work_part,
        target_feature=united_body_feat,
        tool_features=[frustum_feat],
        tolerance=tol_cfg["boolean"]
    )
    if final_feat:
        info("最终布尔减运算成功！")
    else:
        info("最终布尔减运算失败")

    work_part.ModelingViews.WorkView.Fit()
    info("=" * 50)
    info("模型创建完成！")
    info("=" * 50)

    # 返回特征以便调试或后续操作
    return (
        first_cyl_feat, sphere_feat, subtracted_cyl_feat,
        second_cyl_feat, frustum_feat, final_feat
    )

def get_default_config_v2():
    """获取适配新库函数的默认配置 (使用半径)"""
    return {
        # 第一个圆柱体
        "first_cylinder": {
            "radius": 15.0,          # 原直径30.0 / 2
            "height": 15.0,
            "position": (0.0, 0.0, -50.0), # 此Z为底面中心
            "chamfer_distance": 1.0,
            "chamfer_angle": 45.0,
        },
        # 球体
        "sphere": {
            "radius": 16.0,          # 原直径32.0 / 2
            # 注意：现在 offset 是相对于第一个圆柱体的底面
            "center_offset_from_first_cyl_bottom": 77.95, # -50.0 + 77.95 = 27.95
            "center_offset_z": 27.95,
        },
        # 第二个（底）圆柱体
        "second_cylinder": {
            "radius": 6.0,           # 原直径12.0 / 2
            "height": 46.0,
        },
        # 圆台
        "frustum": {
            "bottom_radius": 2.7624,
            "top_radius": 1.7483,
            "height": 59,
        },
        # 公差
        "tolerances": {
            "chamfer": 0.001,
            "boolean": 0.001,
            "selection": 0.01,
            "section": (0.001, 0.001, 0.05)
        }
    }



class jijuCreator(MyFeatureCreator):
    def __init__(
        self,
        base_features: List[NXOpen.Features.Feature]=None,
        lcs: LCS = LCS()
    ):
        super().__init__()
        self.first_cyl_cfg = get_default_config_v2()["first_cylinder"]
        self.sphere_cfg = get_default_config_v2()["sphere"]
        self.second_cyl_cfg = get_default_config_v2()["second_cylinder"]
        self.frustum_cfg = get_default_config_v2()["frustum"]
        self.base_features = base_features
        self.lcs = lcs
    def create_hole(self,center:CoordInput=(0.0,0.0,0.0)):
        if self.base_features is None:
            return
        feature=create_cylinder_combination(
            upper_radius=self.first_cyl_cfg["radius"],
            upper_height=self.first_cyl_cfg["height"],
            lower_radius=self.second_cyl_cfg["radius"],
            lower_height=self.second_cyl_cfg["height"],
            center=center,
            lcs=self.lcs
        )
        boolean_subtract(self.base_features,[feature])

    def create_head(self, center: CoordInput):
        center=VectorUtils.to_vec3(center)
        head=create_cylindrical_prism(
            radius=self.first_cyl_cfg["radius"],
            height=self.first_cyl_cfg["height"],
            center=center,
            lcs=self.lcs
            )
        tool=ChamferTool(lcs=self.lcs)
        edges=tool.find_torus_circle_edge(bodys=head, center=center+Vec3(0.0,0.0,self.first_cyl_cfg["height"]), radius=self.first_cyl_cfg["radius"])
        tool.chamfer_edges(edges, self.first_cyl_cfg["chamfer_distance"])
        sphere=create_sphere(radius=self.sphere_cfg["radius"],
                              center=center+Vec3(0.0,0.0,self.sphere_cfg["center_offset_z"]-self.sphere_cfg["radius"]),
                              lcs=self.lcs
                              )
        subtract_feature1 = boolean_subtract(target_feature= head, tool_feature=sphere)
        return subtract_feature1
    def create_shaft(self, center: CoordInput):
        center=VectorUtils.to_vec3(center)
        shaft=create_cylindrical_prism(
            radius=self.second_cyl_cfg["radius"],
            height=self.second_cyl_cfg["height"],
            center=center,
            lcs=self.lcs
            )
        return shaft  
    def create_frustum(self, center: CoordInput):
        center=VectorUtils.to_vec3(center)
        frustum=create_conical_frustum(
            bottom_radius=self.frustum_cfg["bottom_radius"],
            top_radius=self.frustum_cfg["top_radius"],
            height=self.frustum_cfg["height"],
            center=center,
            lcs=self.lcs
        )             
        return frustum
    def create(self, center:CoordInput = (0.0, 0.0, 0.0)):

        center=VectorUtils.to_vec3(center)
        self.create_hole(center)
        head=self.create_head(center+Vec3(0.0,0.0,self.second_cyl_cfg["height"]))
        shaft=self.create_shaft(center)
        frustum=self.create_frustum(center)
        union_feature=boolean_union(target_feature=[head], tool_feature=[shaft])
        feature=boolean_subtract(target_feature=union_feature, tool_feature=frustum)
        self.features.append(feature)
        return feature
        