import NXOpen
from ..geometry import SectionCreator
from ..nx_linalg import *

class MyBuilder:
    def __init__(self, work_part=None, feature_type=""):
        
        if work_part is None:
            session = NXOpen.Session.GetSession()
            work_part = session.Parts.Work
            
        self.work_part = work_part
        self.feature_type = feature_type
    def loft_Sections(self, sections#需要放样的所有截面
                      ):
        loft_builder = self.work_part.Features.CreateThroughCurvesBuilder(None)
        # 设置放样类型

        loft_builder.PatchType = loft_builder.PatchTypes.Multiple
        loft_builder.BodyPreference = loft_builder.BodyPreferenceTypes.Solid
        for section in sections:
            loft_builder.SectionsList.Append(section)
        # Alignment（对齐两截面）
        loft_builder.Alignment.SetSections(sections)
        # 提交特征
        loft_feature = loft_builder.CommitFeature()
        loft_builder.Destroy()
        return loft_feature

    # 创建拉伸特征
    def extrude_Section(self, section, height, direction: CoordInput = (0.0, 0.0, 1.0)):
        extrude_builder = self.work_part.Features.CreateExtrudeBuilder(NXOpen.Features.Feature.Null)
        extrude_builder.Section = section

        extrude_builder.Direction = self.work_part.Directions.CreateDirection(
            NXOpen.Point3d(0.0, 0.0, 0.0), 
            VectorUtils.from_vec3_to_nx_vector(direction),
            NXOpen.SmartObject.UpdateOption.WithinModeling
        )
        extrude_builder.Limits.EndExtend.Value.SetFormula(str(height))

        feat = extrude_builder.CommitFeature()
        extrude_builder.Destroy()
        return feat
    # 创建旋转特征
    def revolve_Section(self, section, axis):
        revolve_builder = self.work_part.Features.CreateRevolveBuilder(NXOpen.Features.Feature.Null)
        revolve_builder.Section = section
        revolve_builder.Limits.StartExtend.Value.SetFormula("0")
        revolve_builder.Limits.EndExtend.Value.SetFormula("360")
        revolve_builder.Axis = axis
        revolve_builder.BooleanOperation.Type = (
            NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Create
        )
        revolve_feature = revolve_builder.CommitFeature()
        revolve_builder.Destroy()
        return revolve_feature
    # 创建扫掠特征
    def sweep_Section(self, section, #截面
                      path_curve, #导引线
                      direction: CoordInput = (0.0, 0.0, 1.0)#方向
                      ):
        direction = VectorUtils.to_vec3(direction)
        sweep_builder = self.work_part.Features.CreateSweptBuilder(NXOpen.Features.Swept.Null)
        sweep_builder.SectionList.Append(section)
        guide_section = SectionCreator(self.work_part).create_section_from_curves([path_curve])
        sweep_builder.GuideList.Append(guide_section)
        # sweep_builder.GuideList.Append(path_curve) # <-- 直接添加 path_curve（螺旋线）

        sweep_builder.G0Tolerance = 0.01
        sweep_builder.G1Tolerance = 0.01
        sweep_builder.SectionLocation = NXOpen.Features.SweptBuilder.SectionLocationTypes.EndsOfGuides
        sweep_builder.PreserveShapeOption = False
        sweep_builder.ScalingMethod.ScalingOption = NXOpen.GeometricUtilities.ScalingMethodBuilder.ScalingOptions.Constant
        sweep_builder.OrientationMethod.OrientationOption = (
            NXOpen.GeometricUtilities.OrientationMethodBuilder
            .OrientationOptions.ByVectorDirection
        )
        
        sweep_builder.OrientationMethod.OrientationOption = NXOpen.GeometricUtilities.OrientationMethodBuilder.OrientationOptions.ByVectorDirection
        # 这里的 origin_dummy 只是占位符，不影响方向
        origin_dummy = NXOpen.Point3d(0.0, 0.0, 0.0)
        # 使用 vZ (direction) 作为扫掠的参考矢量
        sweep_builder.OrientationMethod.OrientationVector = self.work_part.Directions.CreateDirection(origin_dummy,
                                                                                                      VectorUtils.from_vec3_to_nx_vector(direction),
                                                                                                      NXOpen.SmartObject.UpdateOption.WithinModeling)
        # 生成扫掠体
        sweep_feature = sweep_builder.CommitFeature()
        sweep_builder.Destroy()
        return sweep_feature
        
