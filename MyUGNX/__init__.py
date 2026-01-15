# ==========================================
# MyUGNX 核心库入口
# 整合所有子模块，提供统一 API
# ==========================================

# 1. 基础工具
from .nx_linalg import *

# 2. 核心操作 (布尔、染色、移动)
from .operations import (
    boolean_subtract,
    boolean_union,
    boolean_intersection,
    color_faces,get_difference_faces,
    create_hole,delete_objects,set_layer,
    EdgeBlendTool,
    ChamferTool,
    FaceMover
)

# 3. 几何构建 (曲线、多边形) - 如果用户需要底层操作
from .geometry import (
    MyCurve,
    MyPolygon, 
    PolygonCreator,
    SectionCreator,
    PI
)

# 4. 实体创建 (最常用的部分)
from .primitives import *

# 5. 构造器 (如果需要直接操作 Builder)
from .builders import (
    MyBuilder,
    HelixBuilder
)

from .utils import *

# 版本号 (可选)
__version__ = "1.0.0"