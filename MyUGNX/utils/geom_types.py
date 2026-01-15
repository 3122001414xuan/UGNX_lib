import NXOpen
from . import info
from typing import Union, List, Tuple, Dict, Any
import NXOpen

# 面的几何原始类型
GeomFaceType = Union[NXOpen.Face, NXOpen.Body, NXOpen.Features.Feature]
# 面的通用输入类型，支持嵌套、None
FaceInput = Union[
    GeomFaceType,
    List[Any],
    Tuple[Any, ...],
    Dict[str, Any],
    None
]

# 体的几何原始类型
GeomBodyType = Union[NXOpen.Body, NXOpen.Features.Feature]
# 体的通用输入类型，支持嵌套、None
BodyInput = Union[
    GeomBodyType,              
    List[Any],
    Tuple[Any, ...],
    Dict[str, Any],
    None
]

# ----------------------------------------------------
# --- 统一转化入口类 (核心) ---
# ----------------------------------------------------

class GeomConverter:
    """
    几何输入类型转化工具类。
    提供静态方法用于将复杂的输入结构递归地展平为规范的 NXOpen 实体列表。
    """

    @staticmethod
    def to_faces(face_input: FaceInput) -> List[NXOpen.Face]:
        """
        将兼容输入 (FaceInput) 递归地展平为一个 NXOpen.Face 列表。
        """
        all_faces = []

        if face_input is None:
            return all_faces

        # Case 1: 单个 Face
        if isinstance(face_input, NXOpen.Face):
            all_faces.append(face_input)
            return all_faces

        # Case 2: Body → 提取所有 Faces
        if isinstance(face_input, NXOpen.Body):
            all_faces.extend(face_input.GetFaces())
            return all_faces

        # Case 3: Feature → 提取所有 Bodies 的所有 Faces
        if isinstance(face_input, NXOpen.Features.Feature):
            bodies = face_input.GetBodies()
            for body in bodies:
                all_faces.extend(body.GetFaces())
            return all_faces

        # Case 4: list or tuple → 递归展开
        if isinstance(face_input, (list, tuple)):
            for item in face_input:
                # 递归调用静态方法
                all_faces.extend(GeomConverter.to_faces(item))
            return all_faces

        # Case 5: dict → 递归展开 values
        if isinstance(face_input, dict):
            for value in face_input.values():
                # 递归调用静态方法
                all_faces.extend(GeomConverter.to_faces(value))
            return all_faces

        # 其他类型：忽略
        return all_faces

    @staticmethod
    def to_bodies(body_input: BodyInput) -> List[NXOpen.Body]:
        """ 
        将兼容输入 (BodyInput) 递归地展平为一个 NXOpen.Body 列表。 
        """
        all_bodies = []
        if body_input is None: return all_bodies
        
        if isinstance(body_input, NXOpen.Body):
            all_bodies.append(body_input)
            return all_bodies
            
        if isinstance(body_input, NXOpen.Features.Feature):
            bodies = body_input.GetBodies()
            if bodies: all_bodies.extend(bodies)
            return all_bodies
            
        if isinstance(body_input, (list, tuple)):
            for item in body_input:
                # 递归调用静态方法
                all_bodies.extend(GeomConverter.to_bodies(item))
            return all_bodies
            
        if isinstance(body_input, dict):
            for value in body_input.values():
                # 递归调用静态方法
                all_bodies.extend(GeomConverter.to_bodies(value))
            return all_bodies
            
        return all_bodies