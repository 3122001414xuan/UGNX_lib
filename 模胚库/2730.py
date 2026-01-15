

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
                     color_faces,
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

config={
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
    "guide_points":
    [   Vec3(107.0,122.0,0.0),
        Vec3(107.0,-122.0,0.0),
        Vec3(-107.0,-120.0,0.0),#基准角，有偏移，防止反装
        Vec3(-107.0,122.0,0.0)
    ]
       ,#导柱导套的x_y轴坐标
    "face_buttom_screws_points":
    [
        Vec3(107.5,77.0,0.0),
        Vec3(-107.5,77.0,0.0),
        Vec3(-107.5,-77.0,0.0),
        Vec3(107.5,-77.0,0.0)
    ],#面板/底板螺丝的x_y轴坐标
    "return_pin_points":
    [
        Vec3(57.0,120.0,0.0),
        Vec3(57.0,-120.0,0.0),
        Vec3(-57.0,-120.0,0.0),
        Vec3(-57.0,120.0,0.0)
    ],#回针的x_y轴坐标
    "ejector_screws_points":
    [
        Vec3(68.0,138.0,0.0),
        Vec3(-68.0,138.0,0.0),
        Vec3(-68.0,-138.0,0.0),
        Vec3(68.0,-138.0,0.0)
    ],#顶针底板螺丝的x_y轴坐标
    "buttom_screws_points":
    [
        Vec3(107.5,122.0,0.0),
        Vec3(-107.5,122.0,0.0),
        Vec3(107.5,-122.0,0.0),
        Vec3(-107.5,-122.0,0.0)
    ]

}




class MuPei2730Creator:

    """
    MuPei2525Creator 类：用于通过 NXOpen Python API 自动生成 2525 结构的模胚。
    所有几何在指定 LCS 的局部坐标系中定义，支持任意安装朝向。
    """

    def __init__(
        self,
        gap_AB: float=2.0,#板件 AB 两板之间的间隙
        C_height: float=80.0,#C 板高度
        B_height: float=70.0,#B 板高度
        A_height: float=70.0,#A 板高度
        center: CoordInput = (0.0, 0.0, 0.0),  # ← 通用坐标输入
        translucency: int = 0,
    ):
        # --- 基础输入 ---
        self.C_height = C_height
        self.B_height = B_height
        self.A_height = A_height
        self.gap_width = gap_AB
        self.center_local = VectorUtils.to_vec3(center)  # ← 局部原点
        self.translucency = translucency
        self.lcs = LCS(
            origin=self.center_local-Vec3(0.0,0.0,config["height_base_top"]+C_height+B_height+gap_AB),#坐标原点放在模胚的A板下面
            x_axis=Vec3(1.0, 0.0, 0.0),
            y_axis=Vec3(0.0, 1.0, 0.0),
            z_axis=Vec3(0.0, 0.0, 1.0)
        )  # ← 模胚整体坐标系

        # --- 板件容器 ---
        self.boxs: Dict[str, NXOpen.Features.Feature] = {
            'plate_bottom_117': None, 'plate_ejector_base_116': None,
            'plate_ejector_face_115': None, 'block_left_118': None,
            'block_right_118': None, 'plate_B_110': None,
            'plate_A_100': None, 'plate_top_101': None,
        }

        # --- Z 坐标（局部系）---
        self.z_coords: Dict[str, float] = {k: 0.0 for k in self.boxs}#注意这里存储的是相对self.lcs的坐标
        self.z_coords['Z_C_start'] = 0.0

        # --- 颜色映射 ---
        self.plate_colors = {
            'plate_bottom_117': 15, 'plate_ejector_base_116': 7,
            'plate_ejector_face_115': 43, 'block_left_118': 15,
            'block_right_118': 15, 'plate_B_110': 67,
            'plate_A_100': 118, 'plate_top_101': 15,
        }

        # --- 尺寸字典 ---
        self.dims: Dict[str, float] = {
            'L_plate_AB': 0.0, 'L_plate_eject': 0.0, 'block_width': 0.0,
            'X_block_pos': 0.0, 'H_base_top': 0.0, 'H_ejector_base': 0.0,
            'H_ejector_face': 0.0,
            "gap_buttom":5.0,#底板和顶针底板的间隙
             "gap_A_B":gap_AB,#A板B板的间隙
            **{k: 0.0 for k in self.boxs}
        }

        # --- 特征存储 ---
        self.features: Dict[str, List] = {
            'Screw_Holes_Top_A_B': [], 'Guide_Pins_Holes': [],
            'Limit_Pins_Holes': [], 'Ball_Plunger_Holes': [],
        }
        self.base_features: List = []
        self.base_height: float = 0.0

    # =========================================================
    # --- 内部方法：尺寸计算与板件创建 ---
    # =========================================================

    def _calculate_dimensions(self):
        H_base_top = config["height_base_top"]
        H_ejector_base = config["height_ejector_base"]
        H_ejector_face = config["height_ejector_face"]

        L_plate_AB = config["width_AB"]
        L_plate_eject = config["width_ejector_base_face"]
        block_width = config["width_block_left_right"]
        X_block_pos = L_plate_AB / 2 - block_width / 2

        # 写入 dims
        self.dims.update({
            'H_base_top': H_base_top,
            'H_ejector_base': H_ejector_base,
            'H_ejector_face': H_ejector_face,
            'L_plate_AB': L_plate_AB,
            'L_plate_eject': L_plate_eject,
            'block_width': block_width,
            'X_block_pos': X_block_pos,
            'plate_bottom_117': H_base_top,
            'plate_ejector_base_116': H_ejector_base,
            'plate_ejector_face_115': H_ejector_face,
            'block_left_118': self.C_height,
            'block_right_118': self.C_height,
            'plate_B_110': self.B_height,
            'plate_A_100': self.A_height,
            'plate_top_101': H_base_top,
        })
        self.base_height = H_base_top

    def _color(self):
        for name,plate in self.boxs.items():
            color_faces(plate,color_index=self.plate_colors[name])
    def _get_plate_instance(self, key: str, x_width: float, y_width: float, x: float = 0.0, y: float = 0.0):
        center_local = Vec3(x, y, self.z_coords[key])
        return PlateCreator(
            name=key,
            width_x=x_width,
            width_y=y_width,
            height=self.dims[key],
            color_index=self.plate_colors[key],
            translucency=self.translucency,
            lcs=self.lcs  # ← 关键：传递 LCS
        ).create(center=center_local)

    def _create_base_plates(self):
        self._calculate_dimensions()
        dims = self.dims
        current_z =0.0 # 局部 Z 起始

        result_features = []

        # --- 底板 ---
        key = 'plate_bottom_117'
        self.z_coords[key] = current_z
        plate = self._get_plate_instance(key, config["pw"], config["A"], 0.0, 0.0)
        current_z += dims[key]
        self.boxs[key] = plate
        result_features.append(plate)

        # --- 顶针底板 ---
        current_z+=self.dims["gap_buttom"]#底板和顶针底板间存在间隙
        key = 'plate_ejector_base_116'
        self.z_coords[key] = current_z
        plate = self._get_plate_instance(key, dims['L_plate_eject'], config["A"], 0.0, 0.0)
        current_z += dims[key]
        self.boxs[key] = plate
        result_features.append(plate)

        # --- 顶针面板 ---
        key = 'plate_ejector_face_115'
        self.z_coords[key] = current_z
        plate = self._get_plate_instance(key, dims['L_plate_eject'], config["A"], 0.0, 0.0)
        current_z += dims[key]
        self.boxs[key] = plate
        result_features.append(plate)

        # --- 方铁 ---
        Z_C_start = self.z_coords['plate_bottom_117']+self.base_height#方铁位于底板顶部
        self.z_coords['Z_C_start'] = Z_C_start

        for side, sign in [('left', +1), ('right', -1)]:
            key = f'block_{side}_118'
            self.z_coords[key] = Z_C_start
            x_pos = 0.0 + sign * dims['X_block_pos']
            plate = self._get_plate_instance(key, dims['block_width'], config["A"], x_pos, 0.0)
            self.boxs[key] = plate
            result_features.append(plate)

        # --- B 板 ---
        current_z = Z_C_start + self.C_height
        key = 'plate_B_110'
        self.z_coords[key] = current_z
        plate = self._get_plate_instance(key, dims['L_plate_AB'], config["A"], 0.0, 0.0)
        current_z += dims[key]
        self.boxs[key] = plate
        result_features.append(plate)

        # --- A 板 ---
        current_z+=self.dims["gap_A_B"]#AB板间间隔
        key = 'plate_A_100'
        self.z_coords[key] = current_z
        plate = self._get_plate_instance(key, dims['L_plate_AB'], config["A"], 0.0, 0.0)
        current_z += dims[key]
        self.boxs[key] = plate
        result_features.append(plate)

        # --- 面板 ---
        key = 'plate_top_101'
        self.z_coords[key] = current_z
        plate = self._get_plate_instance(key, config["pw"], config["A"], 0.0, 0.0)
        self.boxs[key] = plate
        result_features.append(plate)

        self.base_features = result_features
        return result_features

    # =========================================================
    # --- 内部零件创建（全面 LCS 化）---
    # =========================================================
    def _create_hole(self):
        #=====仅挖孔=======
        #正面局部坐标系
        f_lcs=self.lcs.local_to_new_local(LCS(
            origin=Vec3(0.0, config["A"]/2,0.0 ),
            x_axis=Vec3(1.0, 0.0, 0.0),
            y_axis=Vec3(0.0, 0.0, 1.0),
            z_axis=Vec3(0.0, 1.0, 0.0)))
        #后侧局部坐标系
        b_lcs=self.lcs.local_to_new_local(LCS(
            origin=Vec3(0.0, -config["A"]/2,0.0 ),
            x_axis=Vec3(1.0, 0.0, 0.0),
            y_axis=Vec3(0.0, 0.0, 1.0),
            z_axis=Vec3(0.0, -1.0, 0.0)))

        screw_big = ScrewCreator(
            model="8-M14",
            base_features=self.base_features,
            lcs=f_lcs
        )
        points1=[
                (0.0, self.base_height+self.C_height+self.B_height/2, -30.0),#B版中心
                (0.0, self.base_height+self.C_height+self.B_height+self.A_height/2, -30.0)#A版中心
                
            ]
        for point in points1:
            screw_big.create_hole(point)

        screw_big.set_Lcs(lcs=b_lcs)
        for point in points1:
            screw_big.create_hole(point)
        screw_small = ScrewCreator(
            model="4-M10",
            base_features=self.base_features,
            lcs=f_lcs
        )
        points2=[
                (0.0, self.base_height/2, -20.0),#底板
                (0.0, self.base_height+self.dims["gap_buttom"]+self.dims["plate_ejector_base_116"]/2, -20.0),#顶针底板
                (0.0, self.base_height+self.dims["gap_buttom"]+self.dims["plate_ejector_base_116"]+self.dims["plate_ejector_face_115"]/2, -20.0),#顶针顶板
                (-self.dims['X_block_pos'], self.base_height+self.C_height/2, -20.0),#左方铁
                (self.dims['X_block_pos'], self.base_height+self.C_height/2, -20.0),#右方铁
                (0.0, self.base_height+self.C_height+self.B_height+self.A_height+self.base_height/2, -20.0)#顶板
            ]
        for point in points2:
            screw_small.create_hole(point)
        screw_small.set_Lcs(b_lcs)
        for point in points2:
            screw_small.create_hole(point)

        #底板开孔
        # screw_big_big = ScrewCreator(
        #     head_radius=20.0,
        #     head_height=self.base_height,
        #     shaft_radius=7.0,
        #     shaft_length=30.0,
        #     thread_length=5.0,
        #     base_features=self.base_features,
        #     lcs=self.lcs
        # )
        # screw_big_big.create_hole(center=-Vec3(0.0,0.0,30.0))
        pass
    
    def get_offect_points(self,points:List[Vec3],offset:Vec3):
        return [point+offset for point in points]
    
    def _create_internal_parts(self):
        if not self.base_features:
            raise RuntimeError("必须先运行 _create_base_plates。")

        # 局部坐标系下的关键 Z 值
        z_A = self.z_coords['plate_A_100']
        z_B = self.z_coords['plate_B_110']
        z_base = self.z_coords['plate_bottom_117']
        z_top = self.z_coords['plate_top_101'] + self.dims['plate_top_101']

        H_ejector_face = self.dims['plate_ejector_face_115']
        H_ejector_base = self.dims['plate_ejector_base_116']
        z_buttom_ejector = self.z_coords['plate_ejector_base_116'] +  H_ejector_base
        z_top_ejector = self.z_coords['plate_ejector_face_115'] + H_ejector_face 

        # ==================== A 板限====================
        #定位环
        # PositioningCreator(lcs=self.lcs,base_features=self.base_features).create(center=Vec3(0.0, 0.0,z_top-5.0))

        # #向下挖去一个圆台
        # conical_frustum=create_conical_frustum(
        #     top_radius=45.0,bottom_radius=15.5,height=30.0,center=Vec3(0.0,0.0,z_top-5.0-30.0),lcs=self.lcs
        # )
        # boolean_subtract(self.base_features,conical_frustum)
        # jijuCreator(lcs=self.lcs,base_features=self.base_features).create(center=Vec3(0.0, 0.0,z_A))

        #导套
        guidebush = GuideBushCreator(
            model="default",
            base_features=self.base_features,
            lcs=self.lcs  # ← 传递 LCS
        ).set_height(self.A_height)
        guidebush.create_by_points(self.get_offect_points(config["guide_points"],Vec3(0.0, 0.0, z_A)))
        # color_face(guidebush.get_features(),color_index=58)
        #导柱
        guidepillar=GuidePillarCreator(
            model="default",
            base_features=self.base_features,
            lcs=self.lcs
            ).set_height(total_height=self.A_height+self.B_height-12.0)
        guidepillar.create_by_points(self.get_offect_points(config["guide_points"],Vec3(0.0, 0.0, z_B)))
        # color_face(guidepillar.get_features(),color_index=58)

        # ==================== 顶板螺钉 ====================
        screw1 = ScrewCreator(
            model="8-M14",
            base_features=self.base_features,
            lcs=self.lcs
        )
        screw1.create_by_points(self.get_offect_points(config["face_buttom_screws_points"],Vec3(0.0, 0.0, z_top-44.0)))
        # color_face(screw1.get_features(),color_index=40)


        # ==================== B 板导套座 ====================
        

        # ==================== 顶针区弹簧孔 ====================
        return_pin=ReturnPinCreator(base_features=self.base_features,
            lcs=self.lcs).set_height(total_height=self.B_height+self.C_height+self.gap_width-self.dims["plate_ejector_base_116"]-self.dims["gap_buttom"])

        return_pin.create_by_points(self.get_offect_points(config["return_pin_points"],Vec3(0.0, 0.0, z_buttom_ejector)))


        # spring=SpringCreator(lcs=self.lcs,base_features=self.base_features)
        # polygon_spring=polygon_return_pin.offset(Vec3(0.0,0.0,H_ejector_face))
        # spring.create_by_points(polygon_spring.get_points())
        # bin_height=10.0+4.8
        # bin_lcs=self.lcs.local_to_new_local(LCS(
        #     origin=Vec3(0.0, 0.0, self.z_coords["Z_C_start"]+bin_height),
        #     x_axis=Vec3(1.0, 0.0, 0.0),
        #     y_axis=Vec3(0.0, 1.0, 0.0),
        #     z_axis=Vec3(0.0, 0.0, -1.0),
        # ))
        # garbagepin=GarbagePinCreator(base_features=self.base_features,lcs=bin_lcs)
        # bin_polygon=PolygonCreator(lcs=bin_lcs).create_rectangle(
        #     x_width=config["pw"]/2 - 52.0,
        #     y_width=config["A"] - 52.0,
        # )
        # garbagepin.create_by_points(bin_polygon.get_points())
        # bin_polygon.show(False)
        # polygon_spring.show(False)
        

        #限位柱和对应的螺丝
        # guidebush= LimitPostCreator(lcs=self.lcs,base_features=self.base_features)
        # guidebush.create(center=(0.0, 0.0+config["A"]/2.0-30.0, z_top_ejector))
        # guidebush.create(center=(0.0, 0.0-(config["A"]/2.0-30.0), z_top_ejector))
        

        # ==================== 撑头和其螺丝 ====================
        # lcs_support_head=self.lcs.local_to_new_local(LCS(
        #     origin=Vec3(0.0, 0.0, z_B),
        #     x_axis=Vec3(1.0, 0.0, 0.0),
        #     y_axis=Vec3(0.0, 1.0, 0.0),
        #     z_axis=Vec3(0.0, 0.0, -1.0),
        # ))
        # support_head=SupportHeadCreator(lcs=lcs_support_head,base_features=self.base_features)
        # points_support_head=[
        #     Vec3(40.0,0.0,0.0),
        #     Vec3(-40.0,0.0,0.0),
        #     Vec3(0.0,50.0,0.0),
        #     Vec3(0.0,-50.0,0.0)
        # ]
        # support_head.create_by_points(points_support_head)
        # lcs_support_screw=lcs_support_head.translate(Vec3(0.0,0.0,-(self.C_height+self.base_height-38.0)))
        # support_screw=ScrewCreator(
        #     base_features=self.base_features,
        #     lcs=lcs_support_screw
        # ).init("6.5")
        # support_screw.create_by_points(points_support_head)

        




        # ==================== 底部连接螺钉（反向）====================
        screw2_height =self.C_height +self.B_height/2.0
        # 反向 LCS：Z 轴向下

        screw2_lcs = self.lcs.local_to_new_local(LCS(
            origin=Vec3(0.0, 0.0, screw2_height),
            x_axis=Vec3(1.0, 0.0, 0.0),
            y_axis=Vec3(0.0, 1.0, 0.0),
            z_axis=Vec3(0.0, 0.0, -1.0),
        ))
        screw2 = ScrewCreator(
            model="8-M14",
            lcs=screw2_lcs,
            base_features=self.base_features
        ).set_height(total_height=screw2_height)

        screw2.create_by_points(config["face_buttom_screws_points"])
        # color_face(screw2.get_features(),color_index=24)

        # ==================== 其他螺钉====================
        screw3_lcs = self.lcs.local_to_new_local(LCS(
            origin=Vec3(0.0, 0.0, self.z_coords["plate_ejector_face_115"]+ self.dims["plate_ejector_face_115"]),
            x_axis=Vec3(1.0, 0.0, 0.0),
            y_axis=Vec3(0.0, 1.0, 0.0),
            z_axis=Vec3(0.0, 0.0, -1.0),
        ))
        screw3 = ScrewCreator(
            model="4-M10",
            base_features=self.base_features,
            lcs=screw3_lcs
        )
        screw3.create_by_points(config["ejector_screws_points"])
        # color_face(screw3.get_features(),color_index=24)
        screw4_lcs = self.lcs.local_to_new_local(LCS(
            origin=Vec3(0.0, 0.0, 40.0),
            x_axis=Vec3(1.0, 0.0, 0.0),
            y_axis=Vec3(0.0, 1.0, 0.0),
            z_axis=Vec3(0.0, 0.0, -1.0),
        ))
        screw4 = ScrewCreator(
            model="4-M10",
            base_features=self.base_features,
            lcs=screw4_lcs
        ).set_height(total_height=40.0)
        screw4.create_by_points(config["buttom_screws_points"])
        # color_face(screw4.get_features(),color_index=24)

        # 收集所有内部特征
        internal_features = (
            guidebush.get_features() +
            screw1.get_features() +
            screw2.get_features() +
            screw3.get_features() +
            screw4.get_features() 
        )
        return internal_features

    # =========================================================
    # --- 主执行方法 ---
    # =========================================================

    def create_mupei(self):
        base_features = self._create_base_plates()
        internal_features = self._create_internal_parts()
        self._create_hole()
        self._color()
        return base_features + internal_features


creator = MuPei2730Creator(
    C_height=80.0,
    A_height=80.0,
    B_height=70.0,
    gap_AB=2.0,
    center=(0.0,0.0,0.0),
    translucency=100
)
created_features = creator.create_mupei()
remove_all_parameters()