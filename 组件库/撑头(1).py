import NXOpen
import NXOpen.Features
import math





def create_hollow_cylinder(
    work_part,
    outer_diameter=8.0,
    inner_diameter=5.0,

    outer_height=12.0,      # 外圆柱总高度
    hollow_height=12.0,     # 空心长度
    hollow_offset=0.0,      # 空心起点沿 direction 的偏移

    origin=(0.0, 0.0, 0.0),
    direction=(0.0, 0.0, 1.0)
):
    ox, oy, oz = float(origin[0]), float(origin[1]), float(origin[2])
    dx, dy, dz = float(direction[0]), float(direction[1]), float(direction[2])

    dir_vec = NXOpen.Vector3d(dx, dy, dz)

    # ================================================================
    # ① 外圆柱
    # ================================================================
    outer_cyl = work_part.Features.CreateCylinderBuilder(
        NXOpen.Features.Cylinder.Null
    )
    outer_cyl.Diameter.RightHandSide = str(float(outer_diameter))
    outer_cyl.Height.RightHandSide = str(float(outer_height))
    outer_cyl.Origin = NXOpen.Point3d(ox, oy, oz)
    outer_cyl.Direction = dir_vec

    outer_feature = outer_cyl.Commit()
    outer_body = outer_feature.GetBodies()[0]
    outer_cyl.Destroy()

    # ================================================================
    # ② 内圆柱（空心体）
    # ================================================================
    eps = 0.005  # 防止共面 Boolean 失败

    inner_origin = NXOpen.Point3d(
        ox + dx * hollow_offset - dx * eps,
        oy + dy * hollow_offset - dy * eps,
        oz + dz * hollow_offset - dz * eps
    )

    inner_cyl = work_part.Features.CreateCylinderBuilder(
        NXOpen.Features.Cylinder.Null
    )
    inner_cyl.Diameter.RightHandSide = str(float(inner_diameter))
    inner_cyl.Height.RightHandSide = str(float(hollow_height + 2.0 * eps))
    inner_cyl.Origin = inner_origin
    inner_cyl.Direction = dir_vec

    inner_feature = inner_cyl.Commit()
    inner_body = inner_feature.GetBodies()[0]
    inner_cyl.Destroy()

    # ================================================================
    # ③ Boolean Subtract
    # ================================================================
    subtract_builder = work_part.Features.CreateBooleanBuilder(
        NXOpen.Features.BooleanFeature.Null
    )
    subtract_builder.Operation = NXOpen.Features.Feature.BooleanType.Subtract
    subtract_builder.Target = outer_body
    subtract_builder.Tools.Add(inner_body)
    subtract_builder.Commit()
    subtract_builder.Destroy()

    return outer_body


    # outer_diameter=8.0,
    # inner_diameter=5.0,
    #
    # outer_height=12.0,      # 外圆柱总高度
    # hollow_height=12.0,     # 空心长度
    # hollow_offset=0.0,      # 空心起点沿 direction 的偏移  也就是从哪开始挖
    #
    # origin=(0.0, 0.0, 0.0),
    # direction=(0.0, 0.0, 1.0)
def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    create_hollow_cylinder(
        work_part,
        outer_diameter=30.0,
        inner_diameter=6.80,
        outer_height=80.0,
        hollow_height=9.61,
        hollow_offset=80.0-9.61,
        origin=(100.0, 100.0, 100.0),
        direction=(0.0, 0.0, -1.0)
    )


if __name__ == "__main__":
    main()