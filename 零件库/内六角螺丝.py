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
                     EdgeBlendTool,ChamferTool,CoordInput,VectorUtils,
                     Vec3,LCS,color_faces,get_difference_faces,delete_objects,
                     info,GeomConverter,create_hole
                     )

import NXOpen


config={"default":{
                "head_radius": 8.0,
                "head_height": 10.0,
                "shaft_radius": 5.0,
                "shaft_length": 30.0,
                "thread_length": 15.0,
        },
        "6.5":{
                "head_radius": 6.5,
                "head_height": 8.0,
                "shaft_radius": 4.0,
                "shaft_length": 30.0,
                "thread_length": 15.0,
        },
        "8-M14":{
            "head_radius": 10.5,
            "head_height": 14.0,
            "shaft_radius": 7.0,
            "shaft_length": 30.0,
            "thread_length": 15.0,
        },
        "4-M10":{
            "head_radius": 8.0,
            "head_height": 10.0,
            "shaft_radius": 5.0,
            "shaft_length": 25.0,
            "thread_length": 15.0,
        },
        "M6":{
            "head_radius": 5.0,
            "head_height": 6.0,
            "shaft_radius": 3.0,
            "shaft_length": 16.0,
            "thread_length": 10.0,
        },
        "M8":{
                "head_radius": 6.5,
                "head_height": 8.0,
                "shaft_radius": 4.0,
                "shaft_length": 40.0,
                "thread_length": 15.0,
        },
        # "未命名":{
        #     "head_radius": 10.5,
        #     "head_height": 14.0,
        #     "shaft_radius": 7.0,
        #     "shaft_length": 110.0,
        #     "thread_length": 15.0,

        # },
        }


# ==================== 螺丝特征创建器 ====================
class ScrewCreator(MyFeatureCreator):
    """
    螺丝特征创建器（继承自 MyFeatureCreator）
    所有几何在指定 LCS 的局部坐标系中定义。
    """

    def __init__(
        self,
        model:str="default",#模型型号
        base_features=None,
        lcs: LCS = LCS()  # ← 统一使用 LCS
    ):
        super().__init__()  # 初始化 self.features
        
        # 参数存储
        self.model=self.get_config()[model]
        self.head_radius=config[model]["head_radius"]
        self.head_height=config[model]["head_height"]
        self.shaft_radius=config[model]["shaft_radius"]
        self.shaft_length=config[model]["shaft_length"]
        self.thread_length=config[model]["thread_length"]
        self.base_features = base_features
        self.lcs = lcs  # ← 关键：保存 LCS

    def set_height(self,total_height: float = 100.0,):
        self.shaft_length=total_height-self.model["head_height"]
        self.thread_length=self.shaft_length/2.0
        return self

    def set_Lcs(self, lcs: LCS):
        self.lcs = lcs
    def create_hole(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """在基体上打孔（可选）"""
        if self.base_features is None:
            return

        center_local = VectorUtils.to_vec3(center)
        
        # 计算孔位置
        hole_head_center = Vec3(
            center_local.x,
            center_local.y,
            center_local.z + self.shaft_length
        )

        # 创建临时工具体
        hole1 = create_cylindrical_prism(
            radius=self.head_radius + 0.5,
            height=self.head_height,
            center=hole_head_center,
            lcs=self.lcs
        )
        hole2 = create_cylindrical_prism(
            radius=self.shaft_radius + 0.5,
            height=self.shaft_length,
            center=center_local,
            lcs=self.lcs
        )
        tools = [hole1, hole2]
        # base_bodies=GeomConverter.to_bodies(self.base_features)
        # hole_bodies=GeomConverter.to_bodies(tools)
        # if base_bodies ==[]:
        #     Log("base_bodies is empty")
        #     return None
        # if hole_bodies ==[]:
        #     Log("hole_bodies is empty")
        #     return None
        # try:
        #     # 执行布尔减法
        #     features = boolean_subtract(target_feature=base_bodies,tool_feature=hole_bodies)
        #     if features is None:
        #         delete_objects(hole_bodies)
        #         return None
        #     return features

        # except Exception as e:
        #     Log(f"打孔过程中发生异常: {e}")
        #     return None
        create_hole(base_bodies=self.base_features, hole_bodies=tools)
                         
    def create_head(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """创建带内六角的螺帽"""
        center_local = VectorUtils.to_vec3(center)
        # 主圆柱螺帽
        head1 = create_cylindrical_prism(
            radius=self.head_radius,
            height=self.head_height,
            center=center_local,
            lcs=self.lcs
        )
        head_top_center = Vec3(
            center_local.x,
            center_local.y,
            center_local.z + self.head_height
        )
        tool=ChamferTool(lcs=self.lcs)
        edges=tool.find_torus_circle_edge(bodys=head1, center=head_top_center, radius=self.head_radius)
        tool.chamfer_edges(edges, 0.5)
        # 内六角凹槽（居中于螺帽高度一半处）
        hex_center = Vec3(
            center_local.x,
            center_local.y,
            center_local.z + self.head_height / 2
        )
        head2 = create_polygonal_prism(
            radius=self.head_radius * 2 / 3,
            height=self.head_height / 2,
            num_sides=6,
            center=hex_center,
            lcs=self.lcs
        )
        return boolean_subtract(head1, head2)

    def create_shaft(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """创建螺杆（含螺纹段）"""
        center_local = VectorUtils.to_vec3(center)
        # 螺纹段（底部）
        thread = create_cylindrical_prism(
            radius=self.shaft_radius,
            height=self.thread_length,
            center=center_local,
            lcs=self.lcs
        )
        # 光杆段（螺纹之上）
        smooth_center = Vec3(
            center_local.x,
            center_local.y,
            center_local.z + self.thread_length
        )
        smooth_shaft = create_cylindrical_prism(
            radius=self.shaft_radius,
            height=self.shaft_length - self.thread_length,
            center=smooth_center,
            lcs=self.lcs
        )
        tool=EdgeBlendTool(lcs=self.lcs)
        edges=tool.find_torus_circle_edge(bodys=thread, center=center_local, radius=self.shaft_radius)
        tool.blend_edges(edges, 0.5)
        return boolean_union(smooth_shaft, thread)

    def create(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """
        创建完整螺丝：
        - 可选：在 base_features 上打孔
        - 创建螺帽（带内六角）
        - 创建螺杆（含螺纹）
        - 合并为一个特征
        """
        center_local = VectorUtils.to_vec3(center)
        
        # 打孔（如果需要）
        self.create_hole(center=center_local)
        
        # 螺帽位于螺杆顶部
        head_center = Vec3(
            center_local.x,
            center_local.y,
            center_local.z + self.shaft_length
        )
        head = self.create_head(center=head_center)
        shaft = self.create_shaft(center=center_local)
        
        final_feature = boolean_union(head, shaft)
        self.features.append(final_feature)
        return final_feature

    @staticmethod
    def get_config():
        """获取 screw_head 的配置"""
        return config
    
    @staticmethod
    def get_model_height(model: str):
        return config[model]["head_height"]+config[model]["shaft_length"]