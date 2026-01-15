import NXOpen 
import math
from ..nx_linalg import * 
from ..utils import *




def set_layer(bodies:BodyInput=[], layer:int=0) -> bool:
    """
    将体对象移动到指定图层

    Args:
        body: 体对象 
        layer: 目标图层编号 (1-256)

    Returns:
        bool: 操作是否成功
    """
    bodies=GeomConverter.to_bodies(bodies)
    try:
        
        # 确保图层编号在有效范围内
        if layer < 1 or layer > 256:
            log("图层编号超出范围")
            return False
        for body in bodies:
            # 移动体到指定图层
            body.Layer = layer

        return True

    except Exception as e:
        log("移动体到图层失败", e)
        return False