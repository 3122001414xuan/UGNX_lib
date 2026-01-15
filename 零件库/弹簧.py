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
                     create_helical_prism,
                     create_cylindrical_prism,
                     boolean_subtract,
                     boolean_union,
                     EdgeBlendTool,ChamferTool,CoordInput,VectorUtils,
                     Vec3,LCS,color_faces,get_difference_faces
                     )

#弹簧构造器
class SpringCreator(MyFeatureCreator):
    def __init__(
        self,
        radius=25.0-11.2539/2.0,#弹簧半径
        turns=5.25, #弹簧转数
        width=11.2539, #弹簧宽度
        height=5.4803,#弹簧条
        total_height=72.0,#弹簧总高度
        base_features=None,
        lcs: LCS = LCS()  # ← 统一使用 LCS
    ):
        super().__init__()
        self.base_features = base_features
        self.lcs = lcs
        self.radius = radius
        self.pitch = total_height / turns
        self.turns = turns
        self.width = width
        self.height = height
        self.total_height = total_height
    def create_hole(self,center:CoordInput=(0.0,0.0,0.0)):
        if self.base_features is None:
            return
        feature=create_cylindrical_prism(
            radius=self.radius+self.width/2.0+0.5,
            height=self.total_height+1.0,
            center=center,
            lcs=self.lcs
        )
        boolean_subtract(self.base_features,[feature])
        pass
    def create(self,center:CoordInput=(0.0,0.0,0.0)):
        center=VectorUtils.to_vec3(center)
        self.create_hole(center)
        lcs=self.lcs.translate(offset=Vec3(0.0,0.0,-self.pitch/2.0))#向下平移半圈
        feature=create_helical_prism(radius=self.radius,pitch=self.pitch,
                                     turns=self.turns+1,#额外绘制一圈作为冗余
                                     width=self.width,
                                     height=self.height,
                                     center=center,
                                     lcs=lcs)
        top_center=center+Vec3(0.0,0.0,self.pitch*self.turns)
        top_feature=create_cylindrical_prism(radius=self.radius+self.width,height=self.height+self.pitch+1.0,center=top_center,lcs=self.lcs)
        buttom_center=center-Vec3(0.0,0.0,self.height+self.pitch)
        buttom_feature=create_cylindrical_prism(radius=self.radius+self.width,height=self.height+self.pitch+1.0,center=buttom_center,lcs=self.lcs)
        feature=boolean_subtract(target_feature=feature,tool_feature=[top_feature,buttom_feature])
        self.features.append(feature)
        return feature

