# -*- coding: utf-8 -*-
import NXOpen
import NXOpen.Features

def create_cylinders(
    origin_x=0.0, origin_y=0.0,
    cyl1_origin_z=0.0,
    cyl2_origin_z=0.0,
    cyl1_radius=5.0, cyl1_height=40.0,
    cyl2_radius=10.0, cyl2_height=5.0,
    cyl1_dir_x=0.0, cyl1_dir_y=0.0, cyl1_dir_z=-1.0,
    cyl2_dir_x=0.0, cyl2_dir_y=0.0, cyl2_dir_z=1.0
):
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    # 创建圆柱体1
    cyl1_builder = work_part.Features.CreateCylinderBuilder(None)
    cyl1_builder.Origin = NXOpen.Point3d(origin_x, origin_y, cyl1_origin_z)
    cyl1_builder.Diameter.RightHandSide = str(cyl1_radius * 2)
    cyl1_builder.Height.RightHandSide = str(cyl1_height)
    cyl1_builder.Direction = NXOpen.Vector3d(cyl1_dir_x, cyl1_dir_y, cyl1_dir_z)
    cyl1_feature = cyl1_builder.CommitFeature()
    cyl1_builder.Destroy()

    # 创建圆柱体2
    cyl2_builder = work_part.Features.CreateCylinderBuilder(None)
    cyl2_builder.Origin = NXOpen.Point3d(origin_x, origin_y, cyl2_origin_z)
    cyl2_builder.Diameter.RightHandSide = str(cyl2_radius * 2)
    cyl2_builder.Height.RightHandSide = str(cyl2_height)
    cyl2_builder.Direction = NXOpen.Vector3d(cyl2_dir_x, cyl2_dir_y, cyl2_dir_z)
    cyl2_feature = cyl2_builder.CommitFeature()
    cyl2_builder.Destroy()

    work_part.ModelingViews.WorkView.Fit()

# 调用
create_cylinders(
    origin_x=0.0, origin_y=0.0,
    cyl1_origin_z=0.0,
    cyl2_origin_z=0.0,
    cyl1_radius=3.0, cyl1_height=4.0,
    cyl2_radius=1.5, cyl2_height=130.0,
    cyl1_dir_x=0.0, cyl1_dir_y=0.0, cyl1_dir_z=-1.0,  
    cyl2_dir_x=0.0, cyl2_dir_y=0.0, cyl2_dir_z=1.0    )