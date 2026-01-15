# 暴露基本体 (长方体, 圆柱, 圆锥等)
from .primitive_shapes import (
    create_box,
    create_cylindrical_prism, 
    create_conical_frustum,
    create_cone,
    create_polygonal_prism,
    create_polygonal_frustum,
    create_sphere,
)

# 暴露高级体 (螺丝, 弹簧, 复杂多面体)
from .complex_shapes import (
    create_helical_prism,
    create_hollow_cylinder,
    create_cylinder_combination,
    create_torus
)