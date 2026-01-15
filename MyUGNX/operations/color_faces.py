import NXOpen
from ..utils import *

import NXOpen


def get_difference_faces(face_input1: FaceInput, face_input2: FaceInput) -> List[NXOpen.Face]:
    """
    获取 face_input1 中有、但 face_input2 中没有的面（基于 NXOpen.Face.Tag 判等）。
    
    用途示例：
      - 布尔操作前后，找出新增的孔内壁
      - 对比两个特征的表面差异
    
    :param face_input1: 输入1（保留其独有的面）
    :param face_input2: 输入2（作为排除依据）
    :return: List[NXOpen.Face] —— face_input1 独有的面
    """
    faces1 = GeomConverter.to_faces(face_input1)
    faces2 = GeomConverter.to_faces(face_input2)

    # 将 faces2 的 Tag 转为集合，用于快速查找
    tags2 = set(face.Tag for face in faces2)

    # 保留 faces1 中 Tag 不在 tags2 中的面
    difference_faces = [face for face in faces1 if face.Tag not in tags2]

    return difference_faces

def color_faces(
    face_input: FaceInput, 
    color_index: int = -1,          # ← 默认 -1 表示不改颜色
    translucency: int = -1         # ← 透明度，取值范围 0-100,为0时完全不透明，100时完全透明
):
    """
    给指定的面着色和/或设置透明度。
    
    - 若 color_index >= 1：设置颜色
    - 若 color_index == -1（或 <= 0）：保留原有颜色，仅设置透明度
    
    支持输入：
      - NXOpen.Face / Body / Feature
      - list / tuple / dict / None
    """
    faces = GeomConverter.to_faces(face_input)
    if not faces:
        info("无法获取指定对象中的面。")
        return

    session = NXOpen.Session.GetSession()
    disp_mod = session.DisplayManager.NewDisplayModification()
    disp_mod.ApplyToAllFaces = False

    # 是否设置颜色？
    if color_index >= 1:
        disp_mod.NewColor = color_index
        # disp_mod.SetToNewColor = True
    else:
        pass
    if translucency >= 0:
        disp_mod.NewTranslucency = max(0, min(100, int(translucency)))
    else:
        pass
    disp_mod.Apply(faces)
    disp_mod.Dispose()
