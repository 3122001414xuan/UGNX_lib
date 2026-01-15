import NXOpen
import NXOpen.Features
import math



def create_hollow_cylinder(
    work_part,
    outer_diameter=8.0,
    inner_diameter=5.0,
    height=12.0,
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
    outer_cyl.Diameter.RightHandSide = str(outer_diameter)
    outer_cyl.Height.RightHandSide = str(height)
    outer_cyl.Origin = NXOpen.Point3d(ox, oy, oz)
    outer_cyl.Direction = dir_vec

    outer_feature = outer_cyl.Commit()
    outer_body = outer_feature.GetBodies()[0]
    outer_cyl.Destroy()

    # ================================================================
    # ② 内圆柱（切除，沿 direction 略微前后延伸）
    # ================================================================
    eps = 0.005  # 切除冗余，防止共面失败

    inner_origin = NXOpen.Point3d(
        ox - dx * eps,
        oy - dy * eps,
        oz - dz * eps
    )

    inner_cyl = work_part.Features.CreateCylinderBuilder(
        NXOpen.Features.Cylinder.Null
    )
    inner_cyl.Diameter.RightHandSide = str(inner_diameter)
    inner_cyl.Height.RightHandSide = str(height + 2.0 * eps)
    inner_cyl.Origin = inner_origin
    inner_cyl.Direction = dir_vec

    inner_feature = inner_cyl.Commit()
    inner_body = inner_feature.GetBodies()[0]
    inner_cyl.Destroy()

    # ================================================================
    # ③ Subtract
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



def main():
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    # 1) 先做空心圆柱
    create_hollow_cylinder(
        work_part=work_part,
        outer_diameter=17.5,
        inner_diameter=12.5,
        height=31.0,    origin=(0.0, 0.0, 0.0),
    direction=(0.0, 0.0, 1.0)
    )
 # 1) 先做空心圆柱
    create_hollow_cylinder(
        work_part=work_part,
        outer_diameter=20,
        inner_diameter=12.5,
        height=8,    origin=(0.0, 0.0, 31.0),
    direction=(0.0, 0.0, 1.0)
    )


if __name__ == "__main__":
    main()