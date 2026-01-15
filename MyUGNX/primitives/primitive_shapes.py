import NXOpen
from ..geometry import MyCurve,MyPolygon,PolygonCreator,SectionCreator,PI
from ..builders import MyBuilder
from ..nx_linalg import *

#注1：该代码提供最基础的一级组件



# #一级组件
# # ==================== 多棱台 ====================
# def create_polygonal_frustum(
#     bottom_radius, top_radius, height, num_sides,
#     center=NXOpen.Point3d(0.0, 0.0, 0.0)
# ):
#     session = NXOpen.Session.GetSession()
#     work_part = session.Parts.Work

#     # 计算底部和顶部中心
#     bottom_center = NXOpen.Point3d(center.X, center.Y, center.Z)
#     top_center = NXOpen.Point3d(center.X, center.Y, center.Z + height)

#     polygon_creator = PolygonCreator(work_part)
#     polygon1 = polygon_creator.create_regular_polygon(bottom_radius, num_sides,bottom_center)
#     polygon2 = polygon_creator.create_regular_polygon(top_radius, num_sides,center=top_center)
    
#     section_creator = SectionCreator(work_part)
#     section1 = section_creator.create_section_from_MyPolygon(polygon1)
#     section2 = section_creator.create_section_from_MyPolygon(polygon2)

#     my_builder = MyBuilder(work_part, "Loft")
#     loft_feature = my_builder.loft_Sections([section1, section2])
#     return loft_feature
# # ==================== 圆台 ====================
# def create_conical_frustum(
#     bottom_radius, top_radius, height,
#     center=NXOpen.Point3d(0.0, 0.0, 0.0)
# ):
#     session = NXOpen.Session.GetSession()
#     work_part = session.Parts.Work

#     cure = MyCurve(work_part)
#     bottom_center = NXOpen.Point3d(center.X, center.Y, center.Z)
#     top_center = NXOpen.Point3d(center.X, center.Y, center.Z + height)

#     bottom_circle = cure.create_ellipse(bottom_center, bottom_radius, bottom_radius)
#     top_circle = cure.create_ellipse(top_center, top_radius, top_radius)

#     section_creator = SectionCreator(work_part)
#     section1 = section_creator.create_section_from_curves([bottom_circle])
#     section2 = section_creator.create_section_from_curves([top_circle])

#     my_builder = MyBuilder(work_part)
#     loft_feature = my_builder.loft_Sections([section1, section2])
#     bottom_circle.Blank()
#     top_circle.Blank()
#     return loft_feature
# # ==================== 多棱柱 ====================
# def create_polygonal_prism(
#     radius, height, num_sides:int,
#     center=NXOpen.Point3d(0.0, 0.0, 0.0)
# ):
#     session = NXOpen.Session.GetSession()
#     work_part = session.Parts.Work

#     base_center = NXOpen.Point3d(center.X, center.Y, center.Z)
#     polygon_creator =PolygonCreator(work_part)
#     polygon = polygon_creator.create_regular_polygon(radius=radius, sides=num_sides,center=base_center)
#     section_creator = SectionCreator(work_part)
#     section = section_creator.create_section_from_MyPolygon(polygon)

#     my_builder = MyBuilder(work_part)
#     extrude_feature = my_builder.extrude_Section(section, height)
#     polygon.show(visible=False)
#     return extrude_feature
# # ==================== 圆柱体 ====================
# def create_cylindrical_prism(
#     radius, height,
#     center=NXOpen.Point3d(0.0, 0.0, 0.0)
# ):
#     session = NXOpen.Session.GetSession()
#     work_part = session.Parts.Work
    
#     cure = MyCurve(work_part)
#     base_center = NXOpen.Point3d(center.X, center.Y, center.Z)
#     circle = cure.create_ellipse(base_center, radius, radius)

#     section_creator = SectionCreator(work_part)
#     section = section_creator.create_section_from_curves([circle])

#     my_builder = MyBuilder(work_part)
#     extrude_feature = my_builder.extrude_Section(section, height)
#     circle.Blank()
#     return extrude_feature
# # ==================== 圆锥 ====================
# def create_cone(
#     base_radius=10.0, height=20.0,
#     center:CoordInput=(0.0,0.0,0.0),direction:CoordInput=(0.0,0.0,1.0)
#     ):
#     session = NXOpen.Session.GetSession()
#     work_part = session.Parts.Work

#     ploygon = MyPolygon(work_part, "BasePolygon")
#     section_creator = SectionCreator(work_part)
#     curve=MyCurve(work_part)
#     revolve_builder= MyBuilder(work_part)
#     base_center = NXOpen.Point3d(center.X, center.Y, center.Z)
#     ploygon.add_point(NXOpen.Point3d(base_center.X + base_radius, base_center.Y, base_center.Z))
#     ploygon.add_point(NXOpen.Point3d(base_center.X , base_center.Y, base_center.Z))
#     ploygon.add_point(NXOpen.Point3d(base_center.X, base_center.Y, base_center.Z + height))
#     ploygon.create()
#     section = section_creator.create_section_from_MyPolygon(ploygon)
#     axis=curve.create_axis(
#         center,
#         direction
#     )
#     axis=curve.create_Z_axis()
#     feature=revolve_builder.revolve_Section(section, axis)
#     ploygon.show(visible=False)
#     return feature
# #===================== 长方体=====================
# #创建长方体
# def create_box(x_length, y_length, z_length, center=NXOpen.Point3d(0.0,0.0,0.0)):
#     """创建长方体"""
#     polygon=PolygonCreator().create_rectangle(center=center,x_width=x_length,y_width=y_length)
#     section=SectionCreator().create_section_from_MyPolygon(polygon)
#     feature=MyBuilder().extrude_Section(section=section,height=z_length)
#     polygon.show(False)
#     return feature




# ==================== 球体 ====================
def create_sphere(
    radius: float,
    center: CoordInput = (0.0, 0.0, 0.0),#球在相对坐标系下的底面中心
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    """
    创建球体（通过绕 LCS 的 Y 轴旋转半圆）
    
    :param radius: 球体半径
    :param center: 局部坐标系中的球心
    :param lcs: 局部坐标系（默认全局坐标系）
    :return: 球体特征
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work
    center_local = VectorUtils.to_vec3(center)

    
    curve_creator = MyCurve(work_part, lcs=lcs)
    arc=curve_creator.create_arc_by_angles(radius=radius, start_angle=0.0, end_angle=PI,center=center_local+Vec3(0.0,0.0,radius))

    # 创建截面
    section_creator = SectionCreator(work_part)
    section = section_creator.create_section_from_curves([arc])
    # 创建旋转轴
    axis = curve_creator.create_X_axis(base_point=center_local+Vec3(0.0,0.0,radius))
    # 执行旋转
    revolve_builder = MyBuilder(work_part)
    sphere_feature = revolve_builder.revolve_Section(section, axis)

    # 清理辅助几何
    arc.Blank()
    axis.Blank()

    return sphere_feature


# ==================== 多棱台 ====================
def create_polygonal_frustum(
    bottom_radius: float,
    top_radius: float,
    height: float,
    num_sides: int,
    center: CoordInput = (0.0, 0.0, 0.0),
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    """
    创建多棱台（正多边形截面的锥台）
    :param center: 局部坐标系中的底部中心
    :param lcs: 局部坐标系（默认全局坐标系）
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    center_local = VectorUtils.to_vec3(center)
    top_center_local = Vec3(center_local.x, center_local.y, center_local.z + height)

    polygon_creator = PolygonCreator(work_part, lcs=lcs)
    polygon1 = polygon_creator.create_regular_polygon(bottom_radius, num_sides, center=center_local)
    polygon2 = polygon_creator.create_regular_polygon(top_radius, num_sides, center=top_center_local)

    section_creator = SectionCreator(work_part)
    section1 = section_creator.create_section_from_MyPolygon(polygon1)
    section2 = section_creator.create_section_from_MyPolygon(polygon2)

    my_builder = MyBuilder(work_part, "Loft")
    loft_feature = my_builder.loft_Sections([section1, section2])
    return loft_feature


# ==================== 圆台 ====================
def create_conical_frustum(
    bottom_radius: float,
    top_radius: float,
    height: float,
    center: CoordInput = (0.0, 0.0, 0.0),
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    """
    创建圆台（圆锥截体）
    :param center: 局部坐标系中的底部中心
    :param lcs: 局部坐标系
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    center_local = VectorUtils.to_vec3(center)
    top_center_local = Vec3(center_local.x, center_local.y, center_local.z + height)

    curve_creator = MyCurve(work_part, lcs=lcs)
    bottom_circle = curve_creator.create_ellipse(bottom_radius, bottom_radius, center=center_local)
    top_circle = curve_creator.create_ellipse(top_radius, top_radius, center=top_center_local)

    section_creator = SectionCreator(work_part)
    section1 = section_creator.create_section_from_curves([bottom_circle])
    section2 = section_creator.create_section_from_curves([top_circle])

    my_builder = MyBuilder(work_part)
    loft_feature = my_builder.loft_Sections([section1, section2])

    bottom_circle.Blank()
    top_circle.Blank()
    return loft_feature


# ==================== 多棱柱 ====================
def create_polygonal_prism(
    radius: float,
    height: float,
    num_sides: int,
    center: CoordInput = (0.0, 0.0, 0.0),
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    """
    创建正多棱柱
    :param center: 局部坐标系中的底面中心
    :param lcs: 局部坐标系
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    center_local = VectorUtils.to_vec3(center)
    polygon_creator = PolygonCreator(work_part, lcs=lcs)
    polygon = polygon_creator.create_regular_polygon(radius=radius, sides=num_sides, center=center_local)

    section_creator = SectionCreator(work_part)
    section = section_creator.create_section_from_MyPolygon(polygon)

    my_builder = MyBuilder(work_part)
    # 拉伸方向为 LCS 的 Z 轴
    extrude_feature = my_builder.extrude_Section(section, height, direction=lcs.z_axis)

    polygon.show(visible=False)
    return extrude_feature


# ==================== 圆柱体 ====================
def create_cylindrical_prism(
    radius: float,
    height: float,
    center: CoordInput = (0.0, 0.0, 0.0),
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    """
    创建圆柱体
    :param center: 局部坐标系中的底面中心
    :param lcs: 局部坐标系
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    center_local = VectorUtils.to_vec3(center)
    curve_creator = MyCurve(work_part, lcs=lcs)
    circle = curve_creator.create_ellipse(radius, radius, center=center_local)

    section_creator = SectionCreator(work_part)
    section = section_creator.create_section_from_curves([circle])

    my_builder = MyBuilder(work_part)
    extrude_feature = my_builder.extrude_Section(section, height, direction=lcs.z_axis)

    circle.Blank()
    return extrude_feature


# ==================== 圆锥 ====================
def create_cone(
    base_radius: float = 10.0,
    height: float = 20.0,
    center: CoordInput = (0.0, 0.0, 0.0),
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    """
    创建圆锥（绕 LCS Z 轴旋转）
    :param center: 局部坐标系中的底面中心
    :param lcs: 局部坐标系（轮廓在 LCS 的 XZ 平面）
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    center_local = VectorUtils.to_vec3(center)
    p1 = Vec3(center_local.x + base_radius, center_local.y, center_local.z)     # 底边外侧
    p2 = center_local                                                          # 轴线起点
    p3 = Vec3(center_local.x, center_local.y, center_local.z + height)         # 锥尖

    curve_creator = MyCurve(work_part, lcs=lcs)
    line1 = curve_creator.create_line(p1, p2)  # 半径
    line2 = curve_creator.create_line(p2, p3)  # 高度
    line3 = curve_creator.create_line(p3, p1)  # 斜边

    section_creator = SectionCreator(work_part)
    section = section_creator.create_section_from_curves([line1, line2, line3])

    # 旋转轴：沿 LCS Z 轴（从 p2 到 p3）
    axis = curve_creator.create_axis(p2, p3)

    revolve_builder = MyBuilder(work_part)
    feature = revolve_builder.revolve_Section(section, axis)

    # 清理辅助几何
    for geom in [line1, line2, line3]:
        geom.Blank()
    axis.Blank()

    return feature


# ==================== 长方体 ====================
def create_box(
    x_length: float,
    y_length: float,
    z_length: float,
    center: CoordInput = (0.0, 0.0, 0.0),
    lcs: LCS = LCS()
) -> NXOpen.Features.Feature:
    """
    创建长方体（LCS Z 轴为高度方向）
    :param center: 局部坐标系中的底面中心
    :param lcs: 局部坐标系
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    center_local = VectorUtils.to_vec3(center)
    polygon_creator = PolygonCreator(work_part, lcs=lcs)
    polygon = polygon_creator.create_rectangle(
        center=center_local,
        x_width=x_length,
        y_width=y_length
    )

    section_creator = SectionCreator(work_part)
    section = section_creator.create_section_from_MyPolygon(polygon)

    builder = MyBuilder(work_part)
    feature = builder.extrude_Section(section=section, height=z_length, direction=lcs.z_axis)

    polygon.show(False)
    return feature
