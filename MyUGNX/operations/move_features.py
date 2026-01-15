import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
# ==================== 特征移动 ====================
#不推荐使用，尚未完善
class FaceMover:
    def __init__(self, work_part=None):
        if work_part is None:
            session = NXOpen.Session.GetSession()
            work_part = session.Parts.Work
        self.work_part = work_part

    def move_faces_by_axis(
        self,
        faces,#需要移动的面
        axis,#移动参考轴
        distance: float = 0.0,#移动偏移距离
        angle_deg: float = 0.0#
    ):

        # 创建移动面构建器
        builder = self.work_part.Features.CreateAdmMoveFaceBuilder(NXOpen.Features.AdmMoveFace.Null)

        # 配置面选择
        builder.FaceToMove.CoplanarEnabled = False
        builder.FaceToMove.CoplanarAxesEnabled = False
        builder.FaceToMove.CoaxialEnabled = False
        builder.FaceToMove.SameOrbitEnabled = False
        builder.FaceToMove.EqualDiameterEnabled = False
        builder.FaceToMove.TangentEnabled = False
        builder.FaceToMove.SymmetricEnabled = False
        builder.FaceToMove.OffsetEnabled = False
        builder.FaceToMove.RigidBodyFaceEnabled = False
        builder.FaceToMove.UseFindClone = True
        builder.FaceToMove.UseFindRelated = True
        builder.FaceToMove.UseFaceBrowse = True
        builder.FaceToMove.RelationScope = 1023  # 全部关联
        builder.FaceToMove.CloneScope = 511
        # 设置要移动的面
        selectionIntentRuleOptions1 = self.work_part.ScRuleFactory.CreateRuleOptions()
        selectionIntentRuleOptions1.SetSelectedFromInactive(False)
        rule = self.work_part.ScRuleFactory.CreateRuleFaceDumb(faces,  selectionIntentRuleOptions1)
        selectionIntentRuleOptions1.Dispose()
        rules2 = [None] * 1 
        rules2[0] = rule
        builder.FaceToMove.FaceCollector.ReplaceRules(rules2, False)
        # 设置运动类型：距离+角度
        if abs(distance) < 1e-6:
            # 如果角度也为零，则不需要移动，直接返回
            if abs(angle_deg) < 1e-6:
                builder.Destroy()
                return

            # 设置运动模式为 Angle
            builder.Motion.Option = NXOpen.GeometricUtilities.ModlMotion.Options.Angle
            
            # 设置旋转轴 (宏录制中记录为 AngularAxis)
            builder.Motion.AngularAxis = axis
            
            # 设置旋转角度 (宏录制中记录为 Angle 属性)
            builder.Motion.Angle.SetFormula(str(angle_deg))
        else:
            builder.Motion.Option = NXOpen.GeometricUtilities.ModlMotion.Options.DistanceAngle
            builder.Motion.DistanceAngle.LinearAxis = axis
            builder.Motion.DistanceAngle.Distance.SetFormula(str(distance))
            builder.Motion.DistanceAngle.Angle.SetFormula(str(angle_deg))

        # 提交操作
        try:
            builder.Commit()
        finally:
            builder.Destroy()

    def move_features_by_axis(
        self,
        features: NXOpen.Features.Feature,
        axis,
        distance: float = 0.0,
        angle_deg: float = 0.0
    ):
        bodies =[]
        for feature in features:
            bodies.extend(feature.GetBodies())
        if not bodies:
            raise ValueError(f"特征 '{feature.Name}' 不包含任何体，无法提取面。")

        all_faces = []
        for body in bodies:
            all_faces.extend(body.GetFaces())

        if not all_faces:
            raise ValueError(f"特征 '{feature.Name}' 的体中未找到任何面。")

        return self.move_faces_by_axis(
            faces=all_faces,
            axis=axis,
            distance=distance,
            angle_deg=angle_deg
        )
