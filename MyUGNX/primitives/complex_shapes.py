import NXOpen
from ..geometry import MyCurve
from ..geometry import SectionCreator,MyPolygon,PolygonCreator
from ..builders import MyBuilder
from ..builders import HelixBuilder
from ..operations import boolean_subtract,boolean_union
from ..nx_linalg import *
from .primitive_shapes import *
#二级组件
# ==================== 空心圆柱 ====================
def create_hollow_cylinder(
    outer_radius: float,
    inner_radius: float,
    height: float,
    center: CoordInput = (0.0, 0.0, 0.0),
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    """
    创建空心圆柱（圆管）
    
    :param outer_radius: 外圆半径
    :param inner_radius: 内圆半径（必须 < outer_radius）
    :param height: 高度（沿 LCS 的 Z 轴方向）
    :param center: 局部坐标系中的底面中心
    :param lcs: 局部坐标系（默认为全局坐标系）
    :return: 布尔减法后的空心圆柱特征
    """
    if inner_radius >= outer_radius:
        raise ValueError("内半径必须小于外半径")

    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    # 将 center 转为局部 Vec3
    center_local = VectorUtils.to_vec3(center)

    # 使用统一的 MyCurve 构造器（传入 LCS）
    curve_creator = MyCurve(work_part, lcs=lcs)

    # 在局部坐标系中创建内外圆（位于 LCS 的 XY 平面）
    outer_circle = curve_creator.create_ellipse(outer_radius, outer_radius, center=center_local)
    inner_circle = curve_creator.create_ellipse(inner_radius, inner_radius, center=center_local)

    # 创建截面
    section_creator = SectionCreator(work_part)
    outer_section = section_creator.create_section_from_curves([outer_circle])
    inner_section = section_creator.create_section_from_curves([inner_circle])

    # 拉伸方向：沿 LCS 的 Z 轴
    direction = lcs.z_axis  # Vec3 → MyBuilder 内部应能处理或转换

    my_builder = MyBuilder(work_part, "Extrude")
    outer_extrude = my_builder.extrude_Section(outer_section, height, direction=direction)
    inner_extrude = my_builder.extrude_Section(inner_section, height, direction=direction)

    # 清理辅助曲线
    outer_circle.Blank()
    inner_circle.Blank()

    # 执行布尔减法：外圆柱 - 内圆柱
    hollow_feature = boolean_subtract(outer_extrude, inner_extrude)
    return hollow_feature

# =================== 螺旋柱 ====================
def create_helical_prism(radius=5.0, 
                         pitch=3.0, 
                         turns=5.5, 
                         width=1.0, 
                         height=1.0,
                         center:CoordInput=(0.0, 0.0, 0.0),
                         lcs=LCS()):
    center = VectorUtils.to_vec3(center)
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    direction = VectorUtils.from_vec3_to_nx_vector(lcs.z_axis)

    #创建螺旋线
    helix=HelixBuilder(work_part=work_part,lcs=lcs)
    helix.create(
        radius, pitch, turns,center=center
    )
    helix_curve=helix.get_curve()
    new_lcs=lcs.local_to_new_local(LCS(
        origin=center+Vec3(radius,0.0,0.0),
        x_axis=Vec3(1.0,0.0,0.0),
        y_axis=Vec3(0.0,0.0,1.0),
        z_axis=Vec3(0.0,1.0,0.0)
    ))
    polygon=PolygonCreator(work_part,lcs=new_lcs).create_rectangle(width,height)
    section=SectionCreator(work_part).create_section_from_MyPolygon(polygon)
    feature=MyBuilder(work_part, "Sweep").sweep_Section(section, helix_curve, direction)
    polygon.show(False)
    helix_curve.Blank()
    return feature

#====================上下组合圆柱================
def create_cylinder_combination(
    upper_radius: float,
    lower_radius: float,
    upper_height: float,
    lower_height: float,
    center: CoordInput = (0.0, 0.0, 0.0),
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    center = VectorUtils.to_vec3(center)
    upper=create_cylindrical_prism(
        radius=upper_radius,
        height=upper_height,
        center=center+Vec3(0.0,0.0,lower_height),
        lcs=lcs
    )
    lower=create_cylindrical_prism(
        radius=lower_radius,
        height=lower_height,
        center=center,
        lcs=lcs
    )
    return boolean_union(upper,lower)

#================== 圆环 =================
def create_torus(
    radius: float=10.0,
    width: float=5.0,
    height: float=5.0,
    center: CoordInput = (0.0, 0.0, 0.0),
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    """
    创建圆环（圆管）
    
    :param radius: 圆环半径
    :param width: 圆环宽度
    :param height: 圆环高度
    :param center: 圆环中心
    :param lcs: 局部坐标系（默认全局坐标系）
    :return: 圆环特征
    """
    
    center_local = VectorUtils.to_vec3(center)
    #引导圆
    guide_circle = MyCurve(lcs=lcs).create_circle(radius=radius,center=center_local+Vec3(0.0,0.0,height/2))
    #创建椭圆截面
    new_lcs=lcs.local_to_new_local(LCS(
        origin=center_local+Vec3(radius,0.0,height/2),
        x_axis=Vec3(1.0,0.0,0.0),
        y_axis=Vec3(0.0,0.0,1.0),
        z_axis=Vec3(0.0,1.0,0.0)
    ))
    # MyCurve(lcs=new_lcs).create_lcs()
    ellipse=MyCurve(lcs=new_lcs).create_ellipse(x_width=width,y_width=height)
    section=SectionCreator().create_section_from_curves([ellipse])
    feature=MyBuilder().sweep_Section(section,guide_circle)
    guide_circle.Blank()#隐藏导引线
    ellipse.Blank()#隐藏椭圆
    return feature