import NXOpen
import NXOpen.Features
from MyUGNX import *
# ==========================================================
# 🥇 基类 (Base Class): MyFeatureCreator
# 作用：定义接口和通用逻辑
# ==========================================================
class MyFeatureCreator:
    def __init__(self):
        # 初始化 features 列表，所有子类都将继承此列表
        self.features = []

    def create(self, center:CoordInput=(0.0, 0.0, 0.0)):
        """核心创建方法 - 必须由子类实现"""
        raise NotImplementedError("Subclass must implement abstract method 'create'")
        
    def create_by_points(self, points):
        """批量创建方法 - 基类中实现通用逻辑"""
        for point in points:
            # 调用子类中重载的 create 方法
            self.create(center=point) 
            
    def get_features(self):
        """获取所有特征的方法"""
        return self.features
