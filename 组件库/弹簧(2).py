import math
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.Preferences


def normalize_vector(vec):
    length = math.sqrt(vec.X ** 2 + vec.Y ** 2 + vec.Z ** 2)
    if length < 1e-6:
        return NXOpen.Vector3d(0, 0, 1)
    return NXOpen.Vector3d(vec.X / length, vec.Y / length, vec.Z / length)


def get_orthogonal_vectors(axis_z):
    # 计算局部坐标系的辅助函数
    axis_z = normalize_vector(axis_z)
    if abs(axis_z.X) < 0.9:
        temp = NXOpen.Vector3d(1.0, 0.0, 0.0)
    else:
        temp = NXOpen.Vector3d(0.0, 1.0, 0.0)

    axis_x = NXOpen.Vector3d(
        temp.Y * axis_z.Z - temp.Z * axis_z.Y,
        temp.Z * axis_z.X - temp.X * axis_z.Z,
        temp.X * axis_z.Y - temp.Y * axis_z.X
    )
    axis_x = normalize_vector(axis_x)

    axis_y = NXOpen.Vector3d(
        axis_z.Y * axis_x.Z - axis_z.Z * axis_x.Y,
        axis_z.Z * axis_x.X - axis_z.X * axis_x.Z,
        axis_z.X * axis_x.Y - axis_z.Y * axis_x.X
    )
    axis_y = normalize_vector(axis_y)
    return axis_x, axis_y, axis_z


def main():
    theSession = NXOpen.Session.GetSession()
    workPart = theSession.Parts.Work

    # ==========================================
    # 1. 关键参数定义 (在这里修改)
    # ==========================================
    #     helix_radius = 5.0  # 螺旋半径
    #     pitch = 2.0  # 螺距
    #     turns = 5.5  # 圈数
    #     section_width = 1.626  # 矩形截面宽度
    #     section_height = 0.930  # 矩形截面高度 (厚度)
    helix_radius = 5.0
    pitch = 2.0
    turns = 5.5
    section_width = 1.626
    section_height = 0.930

    # --- 参数化位置与方向 ---
    spring_origin = NXOpen.Point3d(10.0, 20.0, 30.0)
    # 只要改这里，弹簧方向和扫掠方向都会跟着变
    spring_direction = NXOpen.Vector3d(1.0, 1.0, 1.0)

    # ==========================================
    # 2. 坐标系计算
    # ==========================================
    # vZ 就是你的弹簧方向
    vX, vY, vZ = get_orthogonal_vectors(spring_direction)

    x_outer = helix_radius + (section_width / 2.0)
    x_inner = helix_radius - (section_width / 2.0)
    z_top = section_height / 2.0
    z_bottom = - section_height / 2.0

    # ----------------------------------------------
    #   创建螺旋线
    # ----------------------------------------------
    helixBuilder1 = workPart.Features.CreateHelixBuilder(NXOpen.Features.Helix.Null)
    helixBuilder1.OrientationOption = NXOpen.Features.HelixBuilder.OrientationOptions.Specified
    helixBuilder1.SizeOption = NXOpen.Features.HelixBuilder.SizeOptions.Radius
    helixBuilder1.SizeLaw.Value.SetFormula(str(helix_radius))
    helixBuilder1.PitchLaw.Value.SetFormula(str(pitch))
    helixBuilder1.LengthMethod = NXOpen.Features.HelixBuilder.LengthMethods.Turns
    helixBuilder1.Turns.SetFormula(str(turns))
    helixBuilder1.StartLimit.Expression.SetFormula("0")
    helixBuilder1.EndLimit.Expression.SetFormula(str(pitch * turns))

    # 设置螺旋线坐标系
    xform1 = workPart.Xforms.CreateXform(spring_origin, vX, vY, NXOpen.SmartObject.UpdateOption.WithinModeling, 1.0)
    csys1 = workPart.CoordinateSystems.CreateCoordinateSystem(xform1, NXOpen.SmartObject.UpdateOption.WithinModeling)
    helixBuilder1.CoordinateSystem = csys1

    helixFeature = helixBuilder1.Commit()
    helixBuilder1.Destroy()
    helixCurve = helixFeature.GetEntities()[0]

    # ----------------------------------------------
    #   创建草图
    # ----------------------------------------------
    theSession.BeginTaskEnvironment()
    sketchBuilder = workPart.Sketches.CreateSimpleSketchInPlaceBuilder()

    # 设置草图平面
    xform2 = workPart.Xforms.CreateXform(spring_origin, vX, vZ, NXOpen.SmartObject.UpdateOption.WithinModeling, 1.0)
    csys2 = workPart.CoordinateSystems.CreateCoordinateSystem(xform2, NXOpen.SmartObject.UpdateOption.WithinModeling)

    sketchBuilder.UseWorkPartOrigin = False
    sketchBuilder.CoordinateSystem = csys2
    sketch1 = sketchBuilder.Commit()
    sketchBuilder.Destroy()

    sketch1.Activate(NXOpen.Sketch.ViewReorient.TrueValue)

    # --- 坐标转换函数 (局部 -> 全局) ---
    def local_to_global(local_u, local_v):
        gx = spring_origin.X + (vX.X * local_u) + (vZ.X * local_v)
        gy = spring_origin.Y + (vX.Y * local_u) + (vZ.Y * local_v)
        gz = spring_origin.Z + (vX.Z * local_u) + (vZ.Z * local_v)
        return NXOpen.Point3d(gx, gy, gz)

    pt_top_outer = local_to_global(x_outer, z_top)
    pt_top_inner = local_to_global(x_inner, z_top)
    pt_bot_inner = local_to_global(x_inner, z_bottom)
    pt_bot_outer = local_to_global(x_outer, z_bottom)

    lines = []
    lines.append(workPart.Curves.CreateLine(pt_top_outer, pt_top_inner))
    lines.append(workPart.Curves.CreateLine(pt_top_inner, pt_bot_inner))
    lines.append(workPart.Curves.CreateLine(pt_bot_inner, pt_bot_outer))
    lines.append(workPart.Curves.CreateLine(pt_bot_outer, pt_top_outer))

    for line in lines:
        theSession.ActiveSketch.AddGeometry(line, NXOpen.Sketch.InferConstraintsOption.InferNoConstraints)

    theSession.ActiveSketch.Update()
    theSession.ActiveSketch.Deactivate(NXOpen.Sketch.ViewReorient.TrueValue, NXOpen.Sketch.UpdateLevel.Model)
    theSession.EndTaskEnvironment()

    # ----------------------------------------------
    #   创建扫掠 (修复版)
    # ----------------------------------------------
    sweptBuilder = workPart.Features.CreateSweptBuilder(NXOpen.Features.Swept.Null)

    # [关键优化]: 将公差放宽到 0.1。
    # 如果保持默认的 0.001，在长距离扫掠中计算量呈指数级增长，会导致卡顿。
    sweptBuilder.G0Tolerance = 0.1
    sweptBuilder.G1Tolerance = 0.1

    sweptBuilder.SectionLocation = NXOpen.Features.SweptBuilder.SectionLocationTypes.EndsOfGuides
    sweptBuilder.PreserveShapeOption = False
    sweptBuilder.ScalingMethod.ScalingOption = NXOpen.GeometricUtilities.ScalingMethodBuilder.ScalingOptions.Constant

    # [响应你的要求]: 使用矢量方向，并且直接使用我们计算好的 vZ (spring_direction)
    sweptBuilder.OrientationMethod.OrientationOption = NXOpen.GeometricUtilities.OrientationMethodBuilder.OrientationOptions.ByVectorDirection

    # 这里的 origin_dummy 只是占位符，不影响方向
    origin_dummy = NXOpen.Point3d(0.0, 0.0, 0.0)

    # 使用 vZ (即你输入的 spring_direction) 作为扫掠的参考矢量
    sweptBuilder.OrientationMethod.OrientationVector = workPart.Directions.CreateDirection(origin_dummy, vZ,
                                                                                           NXOpen.SmartObject.UpdateOption.WithinModeling)

    # --- 添加截面 ---
    section1 = workPart.Sections.CreateSection(0.001, 0.01, 0.05)
    sweptBuilder.SectionList.Append(section1)

    seed_u = (x_outer + x_inner) / 2.0
    seed_v = (z_top + z_bottom) / 2.0
    seedPoint = local_to_global(seed_u, seed_v)

    ruleOptions = workPart.ScRuleFactory.CreateRuleOptions()
    ruleOptions.SetSelectedFromInactive(False)
    regionRule = workPart.ScRuleFactory.CreateRuleRegionBoundary(sketch1, lines, seedPoint, 0.001, ruleOptions)
    ruleOptions.Dispose()
    section1.AddToSection([regionRule], NXOpen.NXObject.Null, NXOpen.NXObject.Null, NXOpen.NXObject.Null, seedPoint,
                          NXOpen.Section.Mode.Create, False)

    # --- 添加导向 ---
    section2 = workPart.Sections.CreateSection(0.001, 0.01, 0.05)
    sweptBuilder.GuideList.Append(section2)
    ruleOptions2 = workPart.ScRuleFactory.CreateRuleOptions()
    curveFeatureRule = workPart.ScRuleFactory.CreateRuleCurveFeature([helixFeature], NXOpen.DisplayableObject.Null,
                                                                     ruleOptions2)
    ruleOptions2.Dispose()
    section2.AddToSection([curveFeatureRule], helixCurve, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
                          NXOpen.Point3d(0.0, 0.0, 0.0), NXOpen.Section.Mode.Create, False)

    sweptFeature = sweptBuilder.Commit()
    sweptBuilder.Destroy()

    # --- 上色 ---
    bodies = sweptFeature.GetBodies()
    if len(bodies) > 0:
        dispMod = theSession.DisplayManager.NewDisplayModification()
        dispMod.ApplyToAllFaces = True
        dispMod.NewColor = 32767
        dispMod.Apply(bodies)
        dispMod.Dispose()


if __name__ == '__main__':
    main()




















# def main():
#     theSession = NXOpen.Session.GetSession()
#     workPart = theSession.Parts.Work
#
#     # ==========================================
#     # 1. 关键参数定义 (在这里修改数值)
#     # ==========================================
#     helix_radius = 5.0  # 螺旋半径
#     pitch = 2.0  # 螺距
#     turns = 4.0  # 圈数
#     section_width = 1.626  # 矩形截面宽度
#     section_height = 0.930  # 矩形截面高度 (厚度)
#
#     # 计算草图坐标 (基于螺旋起点在 X 轴)
#     # 螺旋线位于截面中心，因此计算内外边界
#     x_outer = helix_radius + (section_width / 2.0)
#     x_inner = helix_radius - (section_width / 2.0)
#     z_top = section_height / 2.0
#     z_bottom = - section_height / 2.0
#
#     # ----------------------------------------------
#     #   创建螺旋线
#     # ----------------------------------------------
#     helixBuilder1 = workPart.Features.CreateHelixBuilder(NXOpen.Features.Helix.Null)
#     unit1 = helixBuilder1.SizeLaw.Value.Units
#
#     helixBuilder1.OrientationOption = NXOpen.Features.HelixBuilder.OrientationOptions.Specified
#     helixBuilder1.StartAngle.SetFormula("0")
#     helixBuilder1.SizeOption = NXOpen.Features.HelixBuilder.SizeOptions.Radius
#
#     # 参数化设置
#     helixBuilder1.SizeLaw.Value.SetFormula(str(helix_radius))
#     helixBuilder1.SizeLaw.StartValue.SetFormula(str(helix_radius))
#     helixBuilder1.SizeLaw.EndValue.SetFormula(str(helix_radius))
#
#     helixBuilder1.PitchLaw.Value.SetFormula(str(pitch))
#     helixBuilder1.PitchLaw.StartValue.SetFormula(str(pitch))
#     helixBuilder1.PitchLaw.EndValue.SetFormula(str(pitch))
#
#     helixBuilder1.LengthMethod = NXOpen.Features.HelixBuilder.LengthMethods.Turns
#     helixBuilder1.Turns.SetFormula(str(turns))
#
#     helixBuilder1.StartLimit.IsPercentUsed = False
#     helixBuilder1.StartLimit.Expression.SetFormula("0")
#     helixBuilder1.EndLimit.IsPercentUsed = False
#     # 长度限制通常无需手动设置，Turns 已决定长度，这里保持原逻辑
#     helixBuilder1.EndLimit.Expression.SetFormula(str(pitch * turns))
#
#     # 坐标系设置
#     origin1 = NXOpen.Point3d(0.0, 0.0, 0.0)
#     xDirection1 = NXOpen.Vector3d(1.0, 0.0, 0.0)
#     yDirection1 = NXOpen.Vector3d(0.0, 1.0, 0.0)
#     xform1 = workPart.Xforms.CreateXform(origin1, xDirection1, yDirection1,
#                                          NXOpen.SmartObject.UpdateOption.WithinModeling, 1.0)
#     cartesianCoordinateSystem1 = workPart.CoordinateSystems.CreateCoordinateSystem(xform1,
#                                                                                    NXOpen.SmartObject.UpdateOption.WithinModeling)
#     helixBuilder1.CoordinateSystem = cartesianCoordinateSystem1
#
#     helixFeature = helixBuilder1.Commit()
#     helixBuilder1.Destroy()
#
#     # 获取螺旋线曲线对象 (用于后续扫掠导向)
#     helixCurve = helixFeature.GetEntities()[0]
#
#     # ----------------------------------------------
#     #   创建草图 (参数化矩形)
#     # ----------------------------------------------
#     theSession.BeginTaskEnvironment()
#     simpleSketchInPlaceBuilder1 = workPart.Sketches.CreateSimpleSketchInPlaceBuilder()
#
#     # 构建草图平面 (复刻原代码矩阵方向: XZ平面)
#     origin_sketch = NXOpen.Point3d(0.0, 0.0, 0.0)
#     matrix2 = NXOpen.Matrix3x3()
#     matrix2.Xx, matrix2.Xy, matrix2.Xz = 1.0, 0.0, 0.0
#     matrix2.Yx, matrix2.Yy, matrix2.Yz = 0.0, 0.0, 1.0
#     matrix2.Zx, matrix2.Zy, matrix2.Zz = 0.0, -1.0, 0.0
#
#     plane3 = workPart.Planes.CreateFixedTypePlane(origin_sketch, matrix2,
#                                                   NXOpen.SmartObject.UpdateOption.WithinModeling)
#     vector2 = NXOpen.Vector3d(1.0, 0.0, 0.0)
#     direction2 = workPart.Directions.CreateDirection(origin_sketch, vector2,
#                                                      NXOpen.SmartObject.UpdateOption.WithinModeling)
#     point2 = workPart.Points.CreatePoint(origin_sketch)
#
#     xform2 = workPart.Xforms.CreateXformByPlaneXDirPoint(plane3, direction2, point2,
#                                                          NXOpen.SmartObject.UpdateOption.WithinModeling, 0.625, False,
#                                                          False)
#     cartesianCoordinateSystem2 = workPart.CoordinateSystems.CreateCoordinateSystem(xform2,
#                                                                                    NXOpen.SmartObject.UpdateOption.WithinModeling)
#
#     simpleSketchInPlaceBuilder1.UseWorkPartOrigin = False
#     simpleSketchInPlaceBuilder1.CoordinateSystem = cartesianCoordinateSystem2
#
#     sketch1 = simpleSketchInPlaceBuilder1.Commit()
#     simpleSketchInPlaceBuilder1.Destroy()
#     plane3.DestroyPlane()
#
#     sketch1.Activate(NXOpen.Sketch.ViewReorient.TrueValue)
#
#     # --- 参数化绘图逻辑 ---
#     # 定义矩形的四个角点 (Top-Right, Top-Left, Bot-Left, Bot-Right)
#     # 对应原代码的绘制顺序
#     pt_top_outer = NXOpen.Point3d(x_outer, 0.0, z_top)
#     pt_top_inner = NXOpen.Point3d(x_inner, 0.0, z_top)
#     pt_bot_inner = NXOpen.Point3d(x_inner, 0.0, z_bottom)
#     pt_bot_outer = NXOpen.Point3d(x_outer, 0.0, z_bottom)
#
#     # 绘制四条线
#     lines = []
#     lines.append(workPart.Curves.CreateLine(pt_top_outer, pt_top_inner))  # 上边
#     lines.append(workPart.Curves.CreateLine(pt_top_inner, pt_bot_inner))  # 内边
#     lines.append(workPart.Curves.CreateLine(pt_bot_inner, pt_bot_outer))  # 下边
#     lines.append(workPart.Curves.CreateLine(pt_bot_outer, pt_top_outer))  # 外边
#
#     for line in lines:
#         theSession.ActiveSketch.AddGeometry(line, NXOpen.Sketch.InferConstraintsOption.InferNoConstraints)
#
#     theSession.ActiveSketch.Update()
#     theSession.ActiveSketch.Deactivate(NXOpen.Sketch.ViewReorient.TrueValue, NXOpen.Sketch.UpdateLevel.Model)
#     theSession.EndTaskEnvironment()
#
#     # ----------------------------------------------
#     #   创建扫掠
#     # ----------------------------------------------
#     sweptBuilder1 = workPart.Features.CreateSweptBuilder(NXOpen.Features.Swept.Null)
#
#     # 基础设置
#     sweptBuilder1.G0Tolerance = 0.001
#     sweptBuilder1.G1Tolerance = 0.05
#     sweptBuilder1.SectionLocation = NXOpen.Features.SweptBuilder.SectionLocationTypes.EndsOfGuides
#     sweptBuilder1.PreserveShapeOption = False
#
#     # 缩放与方位 (关键设置：保持截面竖直)
#     sweptBuilder1.ScalingMethod.ScalingOption = NXOpen.GeometricUtilities.ScalingMethodBuilder.ScalingOptions.Constant
#     sweptBuilder1.OrientationMethod.OrientationOption = NXOpen.GeometricUtilities.OrientationMethodBuilder.OrientationOptions.ByVectorDirection
#
#     # 设置方位向量 (Z轴)
#     origin_vec = NXOpen.Point3d(0.0, 0.0, 0.0)
#     vector_z = NXOpen.Vector3d(0.0, 0.0, 1.0)
#     sweptBuilder1.OrientationMethod.OrientationVector = workPart.Directions.CreateDirection(origin_vec, vector_z,
#                                                                                             NXOpen.SmartObject.UpdateOption.WithinModeling)
#
#     # --- 添加截面 ---
#     section1 = workPart.Sections.CreateSection(0.00095, 0.001, 0.05)
#     sweptBuilder1.SectionList.Append(section1)
#
#     ruleOptions = workPart.ScRuleFactory.CreateRuleOptions()
#     ruleOptions.SetSelectedFromInactive(False)
#
#     # 使用草图区域规则 (种子点设为矩形几何中心，确保选中)
#     seed_x = (x_outer + x_inner) / 2.0
#     seed_z = (z_top + z_bottom) / 2.0
#     seedPoint = NXOpen.Point3d(seed_x, 0.0, seed_z)
#
#     regionRule = workPart.ScRuleFactory.CreateRuleRegionBoundary(sketch1, lines, seedPoint, 0.001, ruleOptions)
#     ruleOptions.Dispose()
#
#     section1.AddToSection([regionRule], NXOpen.NXObject.Null, NXOpen.NXObject.Null, NXOpen.NXObject.Null, seedPoint,
#                           NXOpen.Section.Mode.Create, False)
#
#     # --- 添加导向 ---
#     section2 = workPart.Sections.CreateSection(0.00095, 0.001, 0.05)
#     sweptBuilder1.GuideList.Append(section2)
#
#     ruleOptions2 = workPart.ScRuleFactory.CreateRuleOptions()
#     ruleOptions2.SetSelectedFromInactive(False)
#     curveFeatureRule = workPart.ScRuleFactory.CreateRuleCurveFeature([helixFeature], NXOpen.DisplayableObject.Null,
#                                                                      ruleOptions2)
#     ruleOptions2.Dispose()
#
#     section2.AddToSection([curveFeatureRule], helixCurve, NXOpen.NXObject.Null, NXOpen.NXObject.Null,
#                           NXOpen.Point3d(0.0, 0.0, 0.0), NXOpen.Section.Mode.Create, False)
#
#     # 提交扫掠
#     sweptFeature = sweptBuilder1.Commit()
#     sweptBuilder1.Destroy()
#
#     # ----------------------------------------------
#     #   通用上色 (替代原有的硬编码 Face ID)
#     # ----------------------------------------------
#     # 获取扫掠生成的实体 Body 并上色
#     bodies = sweptFeature.GetBodies()
#     if len(bodies) > 0:
#         displayModification = theSession.DisplayManager.NewDisplayModification()
#         displayModification.ApplyToAllFaces = True  # 对整个体上色
#         displayModification.NewColor = 32767
#         displayModification.Apply(bodies)
#         displayModification.Dispose()
#
#
# if __name__ == '__main__':
#     main()
#



















