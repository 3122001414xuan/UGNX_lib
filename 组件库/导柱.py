import sys
import os
import NXOpen # 必须在最顶部导入 NXOpen，避免依赖问题
from 零件库.MyFeatureCreator import MyFeatureCreator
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

config={"2730":{
                "head_radius":15.0,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 12.5,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 12.4985,#固定参数
                "upper_cylinder_height": 81.0,#可变参数，总高度 = （A板+B板高度）× 9/10
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "2525":{
                "head_radius":15.0,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 12.5,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 12.4985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0, #固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "2527":{
                "head_radius":15.0,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 12.5,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 12.4985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "2530":{
                "head_radius":15.0,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 12.5,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 12.4985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "2535":{
                "head_radius":15.0,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 12.5,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 12.4985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "2540":{
                "head_radius":15.0,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 12.5,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 12.4985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "2735":{
                "head_radius":15.0,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 12.5,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 12.4985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "2740":{
                "head_radius":15.0,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 12.5,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 12.4985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "3030":{
                "head_radius":17.5,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 15.0,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 14.9985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "3035":{
                "head_radius":17.5,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 15.0,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 14.9985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "3040":{
                "head_radius":17.5,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 15.0,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 14.9985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "3535":{
                "head_radius":17.5,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 15.0,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 14.9985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                },
        "3540":{
                "head_radius":17.5,#固定参数
                "head_height": 8.0,#固定参数
                "lower_cylinder_radius": 15.0,#固定参数
                "lower_cylinder_height": 41.0,#固定参数
                "upper_cylinder_radius": 14.9985,#固定参数
                "upper_cylinder_height": 81.0,
                "oil_groove_radius": 2.0,#固定参数
                "oil_groove_height": 33.5,#固定参数
                }

        }

class GuidePillarCreator(MyFeatureCreator):

    """
    球头塞（或双段圆柱组合体）创建器，继承自 MyFeatureCreator。
    由底段和顶段两个圆柱通过布尔加法组合而成。
    所有几何在指定 LCS 的局部坐标系中定义。
    """

    def __init__(
        self,
        str:str="2730",#模型型号
        total_height: float = 100.0,
        base_features=None,      # ← 新增：基体
        lcs: LCS = LCS()  # ← 统一使用 LCS
    ):
        # 1. 调用父类构造函数，初始化 self.features 列表
        super().__init__()
        
        # 2. 初始化参数
        self.lcs = lcs  # ← 保存局部坐标系
        self.base_features = base_features
        self.model=config[str]
        self.total_height = total_height
        self.model["upper_cylinder_height"]=total_height-self.model["head_height"]-self.model["lower_cylinder_height"]
        # 3. NX 环境（可选）
        self.work_part = NXOpen.Session.GetSession().Parts.Work
    
    # def init(self,model:str):
    #     """
    #     init 的 Docstring
    #     :param model: 导柱型号
    #     """
    #     self.model=config[model]
    #     pass

    def create_hole(self, center: CoordInput = (0.0, 0.0, 0.0)):
        """在基体上打导向孔（贯穿）"""
        if self.base_features is None:
            return

        center_local = VectorUtils.to_vec3(center)
        hole = create_cylinder_combination(
            upper_radius=self.model["upper_cylinder_radius"]+0.5,
            lower_radius=self.model["head_radius"]+0.5,
            upper_height=self.model["upper_cylinder_height"]+self.model["lower_cylinder_height"],
            lower_height=self.model["head_height"],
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
        # --- 1. 创建底段圆柱 ---
        bottom_feature = create_cylindrical_prism(
            radius=self.model["head_radius"],
            height=self.model["head_height"],
            center=center_local,
            lcs=self.lcs
        )
        tool=ChamferTool(lcs=self.lcs)
        edges=tool.find_body_edges_at_z(bodys=bottom_feature,z1=center_local.z,z2=center_local.z)+tool.find_body_edges_at_z(bodys=bottom_feature,z1=center_local.z+self.model["head_height"],z2=center_local.z+self.model["head_height"])
        tool.chamfer_edges(edges,distance1=0.5,distance2=0.5)
        # --- 2. 创建顶段圆柱（位于底段顶部）---
        top_center_local = Vec3(
            x=center_local.x,
            y=center_local.y,
            z=center_local.z + self.model["head_height"]
        )
        top_feature=create_cylinder_combination(
            upper_radius=self.model["upper_cylinder_radius"],
            lower_radius=self.model["lower_cylinder_radius"],
            upper_height=self.model["upper_cylinder_height"],
            lower_height=self.model["lower_cylinder_height"],
            center=top_center_local,
            lcs=self.lcs
        )
        tool=EdgeBlendTool(lcs=self.lcs)
        edges=tool.find_body_edges_at_z(bodys=top_feature,z1=top_center_local.z+self.model["upper_cylinder_height"]+self.model["lower_cylinder_height"],
                                                        z2=top_center_local.z+self.model["upper_cylinder_height"]+self.model["lower_cylinder_height"])
        tool.blend_edges(edges,radius=3.0)
        oil_groove=create_torus(radius=self.model["upper_cylinder_radius"]+1.5,
                                width=self.model["oil_groove_radius"],
                                height=self.model["oil_groove_radius"],
                                center=top_center_local+Vec3(0.0,0.0,self.model["oil_groove_height"]+self.model["lower_cylinder_height"]),
                                lcs=self.lcs
        )
        top_feature=boolean_subtract(target_feature=top_feature, tool_feature=[oil_groove])
        # --- 3. 布尔加法合并 ---
        final_feature = boolean_union(bottom_feature, top_feature)

        # --- 4. 存储到父类特征列表 ---
        self.features.append(final_feature)

        return final_feature
