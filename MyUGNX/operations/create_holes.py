from ..nx_linalg import *
from ..primitives import create_cylindrical_prism
from . import boolean_subtract,boolean_union
from ..utils import *
from .delete_objects import delete_objects
import NXOpen





#不推荐使用，尚未完善
def create_hole(
        base_bodies:BodyInput=[],
        hole_bodies:BodyInput=[]
):
    base_bodies=GeomConverter.to_bodies(body_input=base_bodies)
    hole_bodies=GeomConverter.to_bodies(body_input=hole_bodies)

    if base_bodies ==[]:
        info("base_bodies is empty")
        return None
    if hole_bodies ==[]:
        info("hole_bodies is empty")
        return None
    try:
        # 执行布尔减法
        features = boolean_subtract(target_feature=base_bodies,tool_feature=hole_bodies)
        if features is None:
            delete_objects(hole_bodies)
            return None
        return features

    except Exception as e:
        info(f"打孔过程中发生异常: {e}")
        return None


