
import sys
import os
import NXOpen # 必须在最顶部导入 NXOpen，避免依赖问题

# 核心路径设置代码，精简为一行
# 向上走一级，到达根目录 D:\毕业设计\UGNX_lib
root_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))

# 添加到搜索路径
if root_dir not in sys.path:
    sys.path.append(root_dir)


from MyUGNX  import (create_box,
                     color_faces,set_layer,
                     MyCurve,
                     PolygonCreator,
                     FaceMover,
                     VectorUtils,
                     Vec3,LCS,CoordInput,
                     boolean_subtract,create_conical_frustum,
                     info,remove_all_parameters,
                     PI
                     )
from 零件库 import *
from typing import List,Dict

user_input_params = {
    "C_height": 80.0,   # C 板（方铁）高度
    "B_height": 70.0,   # B 板高度
    "A_height": 80.0,   # A 板高度
    "gap_AB": 2.0,      # A/B 板之间的间隙
    "center": Vec3(0.0, 0.0, 0.0), # 模胚整体中心
    "translucency": 100,
}#这是用户输入的可变参数

MoldBase_config={
    "pw":320.0,#工字模底面板阔度
    "A":300.0,#底面板宽度
    "B":138.0,#顶针底板螺丝的y轴坐标
    "C":122.0,#导柱的y轴坐标
    "C*":120.0,#导柱的Y轴偏移坐标
    "D": 77.0,#顶层/底层的螺丝y轴坐标
    "E": 120.0,#回针的y轴坐标
    "height_base_top": 25.0,#底板和面板的高度
    "height_ejector_base": 20.0,#顶针底板高度
    "height_ejector_face": 15.0,#顶针面板高度
    "width_AB":270.0,#A板B板的宽度
    "width_ejector_base_face": 160.0,#顶针底板/面板宽度
    "width_block_left_right":53.0,#左右方铁的宽度
    "x_return_pin": 57.0,#回针X轴坐标
    "x_guide":107.0,#导柱导套x坐标
    "x_ejector_screws": 68.0,#顶针底板层螺丝x坐标
    "x_buttom_top_screws":107.5,#底板/面板层螺丝x坐标
    "gap_buttom":5.0,#底板和顶针底板的间隙
}#模胚配置参数
# --- 先计算所有必要的Z坐标 ---
# 底板
z_bottom_center = 0.0
h_bottom = MoldBase_config["height_base_top"]

# 顶针底板
z_ejector_base_center =z_bottom_center+ h_bottom + MoldBase_config["gap_buttom"]
h_ejector_base = MoldBase_config["height_ejector_base"]

# 顶针面板
z_ejector_face_center = z_ejector_base_center+MoldBase_config["height_ejector_base"]
h_ejector_face = MoldBase_config["height_ejector_face"]

# 方铁 (坐落在底板上)
block_h = user_input_params["C_height"]
block_z_center = z_bottom_center+h_bottom 
block_x_offset =MoldBase_config["width_AB"]/2.0- MoldBase_config["width_block_left_right"] /2.0

# B板
z_B_center =block_z_center+ user_input_params["C_height"] 
h_B = user_input_params["B_height"]

# A/B间隙
gap_AB = user_input_params["gap_AB"]

# A板
z_A_center = z_B_center+gap_AB+h_B
h_A = user_input_params["A_height"]

# 顶板 (面板)
h_top = MoldBase_config["height_base_top"] # 与底板同高
z_top_center = z_A_center+h_A


config={
    
    "LCS":{
        "normal_lcs":{
            "origin": user_input_params["center"]
            -Vec3(0.0,0.0,MoldBase_config["height_base_top"]+user_input_params["C_height"]+user_input_params["B_height"]+user_input_params["gap_AB"]),
            "x_axis": Vec3(1.0,0.0,0.0),
            "y_axis": Vec3(0.0,1.0,0.0),
            "z_axis": Vec3(0.0,0.0,1.0)
        },#标准坐标系
        "reverse_lcs":{
            "origin": VectorUtils.to_vec3(user_input_params["center"]),
            "x_axis": Vec3(1.0,0.0,0.0),
            "y_axis": Vec3(0.0,1.0,0.0),
            "z_axis": Vec3(0.0,0.0,-1.0)
        },#反向坐标系
    },
    "plates":
    {
    },
    "parts":
    {
        "GuideBush":{
            "creator": GuideBushCreator,#导套生成器
            "model": "default",#导套型号
            "height":user_input_params["A_height"] ,#导套总高度
            "points":
            [
                Vec3(MoldBase_config["x_guide"],MoldBase_config["C"],0.0),
                Vec3(MoldBase_config["x_guide"],-MoldBase_config["C"],0.0),
                Vec3(-MoldBase_config["x_guide"],-MoldBase_config["C*"],0.0),#基准角，有偏移，防止反装
                Vec3(-MoldBase_config["x_guide"],MoldBase_config["C"],0.0)
            ],
            "align": {
                "align_part": "plate_A",#对齐的板子
                "align_type": "buttom",#对齐板子的边缘
                "align_point": "buttom",#该零件的对齐点
            },
            "LCS":"normal_lcs",#使用的坐标系
            "layer":101,
            "color": 5,
        },
        "GuidePillar":{
            "creator":GuidePillarCreator,#导柱生成器
            "model": "default",#导柱型号
            "height": 100.0,#导柱总高度"
            "points":
            [
                Vec3(MoldBase_config["x_guide"],MoldBase_config["C"],0.0),
                Vec3(MoldBase_config["x_guide"],-MoldBase_config["C"],0.0),
                Vec3(-MoldBase_config["x_guide"],-MoldBase_config["C*"],0.0),#基准角，有偏移，防止反装
                Vec3(-MoldBase_config["x_guide"],MoldBase_config["C"],0.0)
            ],#生成点
            "align": {
                "align_part": "plate_B",#对齐的板子
                "align_type": "buttom",#对齐板子的边缘
                "align_point": "buttom",#该零件的对齐点
            },
            "LCS":"normal_lcs",#使用的坐标系
            "layer":102,
            "color": 5,
        },
        "top_screws":{
            "creator":ScrewCreator,# screw生成器
            "model": "8-M14",# screw型号
            "height":ScrewCreator.get_model_height("8-M14"),# screw总高度
            "points":
            [
                Vec3(MoldBase_config["x_buttom_top_screws"],MoldBase_config["D"],0.0),
                Vec3(MoldBase_config["x_buttom_top_screws"],-MoldBase_config["D"],0.0),
                Vec3(-MoldBase_config["x_buttom_top_screws"],-MoldBase_config["D"],0.0),
                Vec3(-MoldBase_config["x_buttom_top_screws"],MoldBase_config["D"],0.0)
            ],
            "align": {
                "align_part": "plate_top",#对齐的板子
                "align_type": "top",#对齐板子的边缘
                "align_point": "top",#该零件的对齐点
            },
            "LCS":"normal_lcs",#使用的坐标系
            "layer":103,
            "color": 5,
        },
        "return_pin":{
            "creator":ReturnPinCreator,
            "model": "default",
            "height":user_input_params["B_height"]+user_input_params["C_height"]+user_input_params["gap_AB"]
            -MoldBase_config["gap_buttom"]-MoldBase_config["height_ejector_base"],
            "points":
            [
                Vec3(MoldBase_config["x_return_pin"],MoldBase_config["E"],0.0),
                Vec3(MoldBase_config["x_return_pin"],-MoldBase_config["E"],0.0),
                Vec3(-MoldBase_config["x_return_pin"],-MoldBase_config["E"],0.0),
                Vec3(-MoldBase_config["x_return_pin"],MoldBase_config["E"],0.0),
            ],
            "align": {
                "align_part": "plate_ejector_face",#对齐的板子
                "align_type": "buttom",#对齐板子的边缘
                "align_point": "buttom",#该零件的对齐点
            },
            "LCS":"normal_lcs",#使用的坐标系
            "layer":104,
            "color": 5,
        },
        "ejector_screws": {
            "creator":ScrewCreator,
            "model":"4-M10",
            "height":"default",#高度"
            "points":
            [
                Vec3(MoldBase_config["x_ejector_screws"],MoldBase_config["B"],0.0),
                Vec3(MoldBase_config["x_ejector_screws"],-MoldBase_config["B"],0.0),
                Vec3(-MoldBase_config["x_ejector_screws"],MoldBase_config["B"],0.0),
                Vec3(-MoldBase_config["x_ejector_screws"],-MoldBase_config["B"],0.0),
            ],
            "align":
            {
                "align_part": "plate_ejector_face",#对齐的板子
                "align_type": "top",#对齐板子的边缘
                "align_point": "buttom",#该零件的对齐点
            },
            "LCS":"reverse_lcs",
            "layer":105,
            "color": 5,
        },
        "buttom_long_screws":{
            "creator":ScrewCreator,# screw生成器
            "model": "8-M14",# screw型号
            "height":user_input_params["C_height"]+user_input_params["B_height"]/2,# screw总高度
            "points":
            [
                Vec3(MoldBase_config["x_buttom_top_screws"],MoldBase_config["D"],0.0),
                Vec3(MoldBase_config["x_buttom_top_screws"],-MoldBase_config["D"],0.0),
                Vec3(-MoldBase_config["x_buttom_top_screws"],-MoldBase_config["D"],0.0),
                Vec3(-MoldBase_config["x_buttom_top_screws"],MoldBase_config["D"],0.0)
            ],
            "align": {
                "align_part": "plate_buttom",#对齐的板子
                "align_type": "buttom",#对齐板子的边缘
                "align_point": "top",#该零件的对齐点
            },
            "LCS":"reverse_lcs",#使用的坐标系
            "layer":106,
            "color": 5,
        },
        "buttom_short_screws":{
            "creator":ScrewCreator,# screw生成器
            "model": "4-M10",# screw型号
            "height":40.0,# screw总高度
            "points":
            [
                Vec3(MoldBase_config["x_buttom_top_screws"],MoldBase_config["C"],0.0),
                Vec3(MoldBase_config["x_buttom_top_screws"],-MoldBase_config["C"],0.0),
                Vec3(-MoldBase_config["x_buttom_top_screws"],MoldBase_config["C"],0.0),
                Vec3(-MoldBase_config["x_buttom_top_screws"],-MoldBase_config["C"],0.0)
            ],
            "align": {
                "align_part": "plate_buttom",#对齐的板子
                "align_type": "buttom",#对齐板子的边缘
                "align_point": "top",#该零件的对齐点
            },
            "LCS":"reverse_lcs",#使用的坐标系
            "layer":107,
            "color": 5,
        },
    }
}

config["plates"] = {
    "plate_buttom": {
        "width_x": MoldBase_config["pw"],
        "width_y": MoldBase_config["A"],
        "height": MoldBase_config["height_base_top"],
        "center": Vec3(0.0, 0.0, z_bottom_center),
        "LCS": "normal_lcs",
        "color": 15,
        "layer":101,
    },  # 底板

    "plate_ejector_base": {
        "width_x": MoldBase_config["width_ejector_base_face"],
        "width_y": MoldBase_config["A"],
        "height": MoldBase_config["height_ejector_base"],
        "center": Vec3(0.0, 0.0, z_ejector_base_center),
        "LCS": "normal_lcs",
        "color": 7,
        "layer":102,
    },  # 顶针底板

    "plate_ejector_face": {
        "width_x": MoldBase_config["width_ejector_base_face"],
        "width_y": MoldBase_config["A"],
        "height": MoldBase_config["height_ejector_face"],
        "center": Vec3(0.0, 0.0, z_ejector_face_center),
        "LCS": "normal_lcs",
        "color": 14,
        "layer":103,
    },  # 顶针面板

    "plate_B": {
        "width_x": MoldBase_config["width_AB"],
        "width_y": MoldBase_config["A"],
        "height": user_input_params["B_height"],
        "center": Vec3(0.0, 0.0, z_B_center),
        "LCS": "normal_lcs",
        "color": 6,
        "layer":104,
    },  # B板

    "plate_A": {
        "width_x": MoldBase_config["width_AB"],
        "width_y": MoldBase_config["A"],
        "height": user_input_params["A_height"],
        "center": Vec3(0.0, 0.0, z_A_center),
        "LCS": "normal_lcs",
        "color": 5,
        "layer":105,
    },  # A板

    "plate_top": {
        "width_x": MoldBase_config["pw"],
        "width_y": MoldBase_config["A"],
        "height": MoldBase_config["height_base_top"],  # 与底板同高
        "center": Vec3(0.0, 0.0, z_top_center),
        "LCS": "normal_lcs",
        "color": 15,
        "layer":106,
    },  # 顶板 (面板)

    "block_left": {
        "width_x": MoldBase_config["width_block_left_right"],
        "width_y": MoldBase_config["A"],
        "height": user_input_params["C_height"],
        "center": Vec3(-block_x_offset, 0.0, block_z_center),
        "LCS": "normal_lcs",
        "color": 8,
        "layer":107,
    },  # 左方铁

    "block_right": {
        "width_x": MoldBase_config["width_block_left_right"],
        "width_y": MoldBase_config["A"],
        "height": user_input_params["C_height"],
        "center": Vec3(block_x_offset, 0.0, block_z_center),
        "LCS": "normal_lcs",
        "color": 8,
        "layer":108,
    },  # 右方铁
}


class MoldBaseCreator:

    """
    MuPei2525Creator 类：用于通过 NXOpen Python API 自动生成 2525 结构的模胚。
    所有几何在指定 LCS 的局部坐标系中定义，支持任意安装朝向。
    """

    def __init__(self):
        self.config=self.get_config()
        self.plates=[]
    def get_config(self):
        return config
        # raise NotImplementedError("Subclass must implement abstract method 'get_config()")
    def _create_plates(self):
        for plate_name, plate_config in self.config["plates"].items():
            plate = PlateCreator(
                name=plate_name,
                width_x=plate_config["width_x"],
                width_y=plate_config["width_y"],
                height=plate_config["height"],
                lcs=self._get_lcs(plate_config["LCS"])
            ).create(plate_config["center"])
            self.plates.append(plate)
            set_layer(plate, plate_config["layer"])
            color_faces(face_input=plate, color_index=plate_config["color"], translucency=0)
    def _get_lcs(self,lcs:str):
        lcs=self.config["LCS"][lcs]
        return LCS(origin=lcs["origin"],
                   x_axis=lcs["x_axis"],
                   y_axis=lcs["y_axis"],
                   z_axis=lcs["z_axis"])
    def _create_parts(self):
        for part_name, part_config in self.config["parts"].items():
            part_creator = part_config["creator"]
            align_part = self.config["plates"][part_config["align"]["align_part"]]
            lcs_center=align_part["center"]
            part_height=part_config["height"]
            if part_height=="default":
                part_height=part_creator.get_model_height(part_config["model"])
            #确保最终坐标系点位位于该零件的底部中心
            if part_config["align"]["align_type"]=="top":
                lcs_center+=Vec3(0.0,0.0,align_part["height"])
            lcs_center=self._get_lcs(align_part["LCS"]).local_to_global(lcs_center)
            part_lcs=self._get_lcs(part_config["LCS"]).translate_to(lcs_center)
            part_creator = part_creator(model=part_config["model"],base_features=self.plates,lcs=part_lcs).set_height(total_height=part_height)
            points=part_config["points"]
            if part_config["align"]["align_point"]=="top":
                points=[point-Vec3(0.0,0.0,part_height) for point in points]
            part_creator.create_by_points(points)
            features=part_creator.get_features()
            set_layer(bodies=features,layer=part_config["layer"])
            color_faces(face_input=features,color_index=part_config["color"])
    def create(self):
        lcs=self._get_lcs("normal_lcs")
        MyCurve(lcs=lcs).create_lcs()
        self._create_plates()
        self._create_parts()

creator=MoldBaseCreator()
created_features = creator.create()
remove_all_parameters()    