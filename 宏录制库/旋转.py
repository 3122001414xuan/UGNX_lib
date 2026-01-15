# NX 2312
# Journal created by Lenovo on Sat Dec 27 15:10:59 2025 中国标准时间

#
import math
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
def main() : 

    theSession  = NXOpen.Session.GetSession() #type: NXOpen.Session
    workPart = theSession.Parts.Work
    displayPart = theSession.Parts.Display
    # ----------------------------------------------
    #   菜单：插入(S)->同步建模(Y)->移动面(M)...
    # ----------------------------------------------
    markId1 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "起点")
    
    admMoveFaceBuilder1 = workPart.Features.CreateAdmMoveFaceBuilder(NXOpen.Features.AdmMoveFace.Null)
    
    admMoveFaceBuilder1.FaceToMove.RelationScope = 1023
    
    admMoveFaceBuilder1.Motion.DistanceAngle.OrientXpress.AxisOption = NXOpen.GeometricUtilities.OrientXpressBuilder.Axis.Passive
    
    admMoveFaceBuilder1.Motion.DistanceAngle.OrientXpress.PlaneOption = NXOpen.GeometricUtilities.OrientXpressBuilder.Plane.Passive
    
    admMoveFaceBuilder1.Motion.AlongCurveAngle.AlongCurve.IsPercentUsed = True
    
    admMoveFaceBuilder1.Motion.AlongCurveAngle.AlongCurve.Expression.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.AlongCurveAngle.AlongCurve.Expression.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.OrientXpress.AxisOption = NXOpen.GeometricUtilities.OrientXpressBuilder.Axis.Passive
    
    admMoveFaceBuilder1.Motion.OrientXpress.PlaneOption = NXOpen.GeometricUtilities.OrientXpressBuilder.Plane.Passive
    
    admMoveFaceBuilder1.FaceToMove.CoplanarEnabled = False
    
    admMoveFaceBuilder1.FaceToMove.CoplanarAxesEnabled = False
    
    admMoveFaceBuilder1.FaceToMove.CoaxialEnabled = False
    
    admMoveFaceBuilder1.FaceToMove.SameOrbitEnabled = False
    
    admMoveFaceBuilder1.FaceToMove.EqualDiameterEnabled = False
    
    admMoveFaceBuilder1.FaceToMove.TangentEnabled = False
    
    admMoveFaceBuilder1.FaceToMove.SymmetricEnabled = False
    
    admMoveFaceBuilder1.FaceToMove.OffsetEnabled = False
    
    admMoveFaceBuilder1.FaceToMove.RigidBodyFaceEnabled = False
    
    admMoveFaceBuilder1.Motion.Option = NXOpen.GeometricUtilities.ModlMotion.Options.DistanceAngle
    
    admMoveFaceBuilder1.Motion.DistanceValue.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.DistanceValue.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.DistanceBetweenPointsDistance.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.DistanceBetweenPointsDistance.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.RadialDistance.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.RadialDistance.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.Angle.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.Angle.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.DistanceAngle.Distance.SetFormula("20")
    
    admMoveFaceBuilder1.Motion.DistanceAngle.Distance.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.DistanceAngle.Angle.SetFormula("30")
    
    admMoveFaceBuilder1.Motion.DistanceAngle.Angle.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.DeltaEnum = NXOpen.GeometricUtilities.ModlMotion.Delta.ReferenceAcsWorkPart
    
    admMoveFaceBuilder1.Motion.DeltaXc.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.DeltaYc.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.DeltaZc.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.AlongCurveAngle.AlongCurve.Expression.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.AlongCurveAngle.AlongCurve.Expression.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.AlongCurveAngle.AlongCurveAngle.SetFormula("0")
    
    admMoveFaceBuilder1.Motion.AlongCurveAngle.AlongCurveAngle.SetFormula("0")
    
    admMoveFaceBuilder1.FaceToMove.CloneScope = 511
    
    admMoveFaceBuilder1.FaceToMove.UseFindClone = True
    
    admMoveFaceBuilder1.FaceToMove.UseFindRelated = True
    
    admMoveFaceBuilder1.FaceToMove.UseFaceBrowse = True
    
    admMoveFaceBuilder1.FaceToMove.RelationScope = 1023
    
    admMoveFaceBuilder1.FaceToMove.CloneScope = 511
    
    theSession.SetUndoMarkName(markId1, "移动面 对话框")
    
    admMoveFaceBuilder1.Motion.Option = NXOpen.GeometricUtilities.ModlMotion.Options.Angle
    
    unit1 = admMoveFaceBuilder1.Motion.RadialOriginDistance.Units
    
    expression1 = workPart.Expressions.CreateSystemExpressionWithUnits("0", unit1)
    
    rotMatrix1 = NXOpen.Matrix3x3()
    
    rotMatrix1.Xx = 0.097173995242435904
    rotMatrix1.Xy = 0.99402484200525509
    rotMatrix1.Xz = -0.049717483092567315
    rotMatrix1.Yx = -0.25479926546184556
    rotMatrix1.Yy = 0.073135665305761752
    rotMatrix1.Yz = 0.96422430418465743
    rotMatrix1.Zx = 0.96209903282808351
    rotMatrix1.Zy = -0.081029549774882539
    rotMatrix1.Zz = 0.26038368438623732
    translation1 = NXOpen.Point3d(-100.92982718044433, -90.822025002430706, 0.93839709570242391)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix1, translation1, 0.48295939624395512)
    
    objects1 = [NXOpen.DisplayableObject.Null] * 1 
    body1 = workPart.Bodies.FindObject("EXTRUDE(887)")
    objects1[0] = body1
    theSession.DisplayManager.BlankObjects(objects1)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    admMoveFaceBuilder1.FaceToMove.FindGeneralClone = True
    
    scCollector1 = admMoveFaceBuilder1.FaceToMove.VirtualFaceCollector
    
    rules1 = []
    scCollector1.ReplaceRules(rules1, False)
    
    selectionIntentRuleOptions1 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions1.SetSelectedFromInactive(False)
    
    faces1 = [NXOpen.Face.Null] * 1 
    extrude1 = workPart.Features.FindObject("EXTRUDE(985)")
    face1 = extrude1.FindObject("FACE 140 {(89,-65,13) EXTRUDE(982)}")
    faces1[0] = face1
    faceDumbRule1 = workPart.ScRuleFactory.CreateRuleFaceDumb(faces1, selectionIntentRuleOptions1)
    
    selectionIntentRuleOptions1.Dispose()
    rules2 = [None] * 1 
    rules2[0] = faceDumbRule1
    admMoveFaceBuilder1.FaceToMove.FaceCollector.ReplaceRules(rules2, False)
    
    objects2 = [NXOpen.DisplayableObject.Null] * 1 
    body2 = workPart.Bodies.FindObject("EXTRUDE(888)")
    objects2[0] = body2
    theSession.DisplayManager.BlankObjects(objects2)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    objects3 = [NXOpen.DisplayableObject.Null] * 1 
    body3 = workPart.Bodies.FindObject("EXTRUDE(889)")
    objects3[0] = body3
    theSession.DisplayManager.BlankObjects(objects3)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    objects4 = [NXOpen.DisplayableObject.Null] * 1 
    body4 = workPart.Bodies.FindObject("EXTRUDE(890)")
    objects4[0] = body4
    theSession.DisplayManager.BlankObjects(objects4)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    objects5 = [NXOpen.DisplayableObject.Null] * 1 
    body5 = workPart.Bodies.FindObject("EXTRUDE(891)")
    objects5[0] = body5
    theSession.DisplayManager.BlankObjects(objects5)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    objects6 = [NXOpen.DisplayableObject.Null] * 1 
    body6 = workPart.Bodies.FindObject("EXTRUDE(892)")
    objects6[0] = body6
    theSession.DisplayManager.BlankObjects(objects6)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    objects7 = [NXOpen.DisplayableObject.Null] * 1 
    body7 = workPart.Bodies.FindObject("EXTRUDE(893)")
    objects7[0] = body7
    theSession.DisplayManager.BlankObjects(objects7)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    objects8 = [NXOpen.DisplayableObject.Null] * 1 
    body8 = workPart.Bodies.FindObject("EXTRUDE(894)")
    objects8[0] = body8
    theSession.DisplayManager.BlankObjects(objects8)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    admMoveFaceBuilder1.FaceToMove.FindGeneralClone = True
    
    scCollector2 = admMoveFaceBuilder1.FaceToMove.VirtualFaceCollector
    
    rules3 = []
    scCollector2.ReplaceRules(rules3, False)
    
    selectionIntentRuleOptions2 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions2.SetSelectedFromInactive(False)
    
    faces2 = [NXOpen.Face.Null] * 2 
    faces2[0] = face1
    extrude2 = workPart.Features.FindObject("EXTRUDE(982)")
    face2 = extrude2.FindObject("FACE 140 {(85,-65,32.5) EXTRUDE(982)}")
    faces2[1] = face2
    faceDumbRule2 = workPart.ScRuleFactory.CreateRuleFaceDumb(faces2, selectionIntentRuleOptions2)
    
    selectionIntentRuleOptions2.Dispose()
    rules4 = [None] * 1 
    rules4[0] = faceDumbRule2
    admMoveFaceBuilder1.FaceToMove.FaceCollector.ReplaceRules(rules4, False)
    
    admMoveFaceBuilder1.FaceToMove.FindGeneralClone = True
    
    scCollector3 = admMoveFaceBuilder1.FaceToMove.VirtualFaceCollector
    
    rules5 = []
    scCollector3.ReplaceRules(rules5, False)
    
    selectionIntentRuleOptions3 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions3.SetSelectedFromInactive(False)
    
    faces3 = [NXOpen.Face.Null] * 3 
    faces3[0] = face1
    faces3[1] = face2
    extrude3 = workPart.Features.FindObject("EXTRUDE(996)")
    face3 = extrude3.FindObject("FACE 140 {(85,65,32.5) EXTRUDE(996)}")
    faces3[2] = face3
    faceDumbRule3 = workPart.ScRuleFactory.CreateRuleFaceDumb(faces3, selectionIntentRuleOptions3)
    
    selectionIntentRuleOptions3.Dispose()
    rules6 = [None] * 1 
    rules6[0] = faceDumbRule3
    admMoveFaceBuilder1.FaceToMove.FaceCollector.ReplaceRules(rules6, False)
    
    admMoveFaceBuilder1.FaceToMove.FindGeneralClone = True
    
    scCollector4 = admMoveFaceBuilder1.FaceToMove.VirtualFaceCollector
    
    rules7 = []
    scCollector4.ReplaceRules(rules7, False)
    
    selectionIntentRuleOptions4 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions4.SetSelectedFromInactive(False)
    
    faces4 = [NXOpen.Face.Null] * 4 
    faces4[0] = face1
    faces4[1] = face2
    faces4[2] = face3
    extrude4 = workPart.Features.FindObject("EXTRUDE(999)")
    face4 = extrude4.FindObject("FACE 140 {(89,65,13) EXTRUDE(996)}")
    faces4[3] = face4
    faceDumbRule4 = workPart.ScRuleFactory.CreateRuleFaceDumb(faces4, selectionIntentRuleOptions4)
    
    selectionIntentRuleOptions4.Dispose()
    rules8 = [None] * 1 
    rules8[0] = faceDumbRule4
    admMoveFaceBuilder1.FaceToMove.FaceCollector.ReplaceRules(rules8, False)
    
    admMoveFaceBuilder1.FaceToMove.FindGeneralClone = True
    
    scCollector5 = admMoveFaceBuilder1.FaceToMove.VirtualFaceCollector
    
    rules9 = []
    scCollector5.ReplaceRules(rules9, False)
    
    selectionIntentRuleOptions5 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions5.SetSelectedFromInactive(False)
    
    faces5 = [NXOpen.Face.Null] * 5 
    faces5[0] = face1
    faces5[1] = face2
    faces5[2] = face3
    faces5[3] = face4
    extrude5 = workPart.Features.FindObject("EXTRUDE(989)")
    face5 = extrude5.FindObject("FACE 140 {(-105,65,32.5) EXTRUDE(989)}")
    faces5[4] = face5
    faceDumbRule5 = workPart.ScRuleFactory.CreateRuleFaceDumb(faces5, selectionIntentRuleOptions5)
    
    selectionIntentRuleOptions5.Dispose()
    rules10 = [None] * 1 
    rules10[0] = faceDumbRule5
    admMoveFaceBuilder1.FaceToMove.FaceCollector.ReplaceRules(rules10, False)
    
    admMoveFaceBuilder1.FaceToMove.FindGeneralClone = True
    
    scCollector6 = admMoveFaceBuilder1.FaceToMove.VirtualFaceCollector
    
    rules11 = []
    scCollector6.ReplaceRules(rules11, False)
    
    selectionIntentRuleOptions6 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions6.SetSelectedFromInactive(False)
    
    faces6 = [NXOpen.Face.Null] * 6 
    faces6[0] = face1
    faces6[1] = face2
    faces6[2] = face3
    faces6[3] = face4
    faces6[4] = face5
    extrude6 = workPart.Features.FindObject("EXTRUDE(992)")
    face6 = extrude6.FindObject("FACE 140 {(-101,65,13) EXTRUDE(989)}")
    faces6[5] = face6
    faceDumbRule6 = workPart.ScRuleFactory.CreateRuleFaceDumb(faces6, selectionIntentRuleOptions6)
    
    selectionIntentRuleOptions6.Dispose()
    rules12 = [None] * 1 
    rules12[0] = faceDumbRule6
    admMoveFaceBuilder1.FaceToMove.FaceCollector.ReplaceRules(rules12, False)
    
    admMoveFaceBuilder1.FaceToMove.FindGeneralClone = True
    
    scCollector7 = admMoveFaceBuilder1.FaceToMove.VirtualFaceCollector
    
    rules13 = []
    scCollector7.ReplaceRules(rules13, False)
    
    selectionIntentRuleOptions7 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions7.SetSelectedFromInactive(False)
    
    faces7 = [NXOpen.Face.Null] * 7 
    faces7[0] = face1
    faces7[1] = face2
    faces7[2] = face3
    faces7[3] = face4
    faces7[4] = face5
    faces7[5] = face6
    extrude7 = workPart.Features.FindObject("EXTRUDE(975)")
    face7 = extrude7.FindObject("FACE 140 {(-105,-65,32.5) EXTRUDE(975)}")
    faces7[6] = face7
    faceDumbRule7 = workPart.ScRuleFactory.CreateRuleFaceDumb(faces7, selectionIntentRuleOptions7)
    
    selectionIntentRuleOptions7.Dispose()
    rules14 = [None] * 1 
    rules14[0] = faceDumbRule7
    admMoveFaceBuilder1.FaceToMove.FaceCollector.ReplaceRules(rules14, False)
    
    admMoveFaceBuilder1.FaceToMove.FindGeneralClone = True
    
    scCollector8 = admMoveFaceBuilder1.FaceToMove.VirtualFaceCollector
    
    rules15 = []
    scCollector8.ReplaceRules(rules15, False)
    
    selectionIntentRuleOptions8 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions8.SetSelectedFromInactive(False)
    
    faces8 = [NXOpen.Face.Null] * 8 
    faces8[0] = face1
    faces8[1] = face2
    faces8[2] = face3
    faces8[3] = face4
    faces8[4] = face5
    faces8[5] = face6
    faces8[6] = face7
    extrude8 = workPart.Features.FindObject("EXTRUDE(978)")
    face8 = extrude8.FindObject("FACE 140 {(-101,-65,13) EXTRUDE(975)}")
    faces8[7] = face8
    faceDumbRule8 = workPart.ScRuleFactory.CreateRuleFaceDumb(faces8, selectionIntentRuleOptions8)
    
    selectionIntentRuleOptions8.Dispose()
    rules16 = [None] * 1 
    rules16[0] = faceDumbRule8
    admMoveFaceBuilder1.FaceToMove.FaceCollector.ReplaceRules(rules16, False)
    
    expression2 = workPart.Expressions.CreateSystemExpressionWithUnits("0", unit1)
    
    coordinates1 = NXOpen.Point3d(-60.684590692709989, -3.3083411442210267, 0.0)
    point1 = workPart.Points.CreatePoint(coordinates1)
    
    newsystemname1 = workPart.Expressions.CreateSystemName("", "_x")
    
    expression3 = workPart.Expressions.CreateSystemExpressionWithUnits("p486_x=-60.68459069271", unit1)
    
    scalar1 = workPart.Scalars.CreateScalarExpression(expression3, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    newsystemname2 = workPart.Expressions.CreateSystemName("", "_y")
    
    expression4 = workPart.Expressions.CreateSystemExpressionWithUnits("p487_y=-3.30834114422103", unit1)
    
    scalar2 = workPart.Scalars.CreateScalarExpression(expression4, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    newsystemname3 = workPart.Expressions.CreateSystemName("", "_z")
    
    expression5 = workPart.Expressions.CreateSystemExpressionWithUnits("p488_z=0", unit1)
    
    scalar3 = workPart.Scalars.CreateScalarExpression(expression5, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    point2 = workPart.Points.CreatePoint(scalar1, scalar2, scalar3, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    point2.RemoveViewDependency()
    
    workPart.Points.DeletePoint(point1)
    
    admMoveFaceBuilder1.Motion.Angle.SetFormula("180")
    
    coordinates2 = NXOpen.Point3d(-20.0, -5.0, 0.0)
    point3 = workPart.Points.CreatePoint(coordinates2)
    
    workPart.Points.DeletePoint(point2)
    
    newsystemname4 = workPart.Expressions.CreateSystemName("", "_x")
    
    expression6 = workPart.Expressions.CreateSystemExpressionWithUnits("p486_x=120", unit1)
    
    scalar4 = workPart.Scalars.CreateScalarExpression(expression6, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    newsystemname5 = workPart.Expressions.CreateSystemName("", "_y")
    
    expression7 = workPart.Expressions.CreateSystemExpressionWithUnits("p487_y=-10", unit1)
    
    scalar5 = workPart.Scalars.CreateScalarExpression(expression7, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    newsystemname6 = workPart.Expressions.CreateSystemName("", "_z")
    
    expression8 = workPart.Expressions.CreateSystemExpressionWithUnits("p488_z=0", unit1)
    
    scalar6 = workPart.Scalars.CreateScalarExpression(expression8, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    point4 = workPart.Points.CreatePoint(scalar4, scalar5, scalar6, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    coordinates18 = NXOpen.Point3d(100.0, -10.0, 0.0)
    point5 = workPart.Points.CreatePoint(coordinates18)
    
    workPart.Points.DeletePoint(point4)
    
    newsystemname7 = workPart.Expressions.CreateSystemName("", "_x")
    
    expression9 = workPart.Expressions.CreateSystemExpressionWithUnits("p486_x=130", unit1)
    
    scalar7 = workPart.Scalars.CreateScalarExpression(expression9, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    newsystemname8 = workPart.Expressions.CreateSystemName("", "_y")
    
    expression10 = workPart.Expressions.CreateSystemExpressionWithUnits("p487_y=-5", unit1)
    
    scalar8 = workPart.Scalars.CreateScalarExpression(expression10, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    newsystemname9 = workPart.Expressions.CreateSystemName("", "_z")
    
    expression11 = workPart.Expressions.CreateSystemExpressionWithUnits("p488_z=0", unit1)
    
    scalar9 = workPart.Scalars.CreateScalarExpression(expression11, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    point6 = workPart.Points.CreatePoint(scalar7, scalar8, scalar9, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    coordinates32 = NXOpen.Point3d(-118.71907307471315, 11.734222858496757, 0.0)
    point7 = workPart.Points.CreatePoint(coordinates32)
    
    newsystemname10 = workPart.Expressions.CreateSystemName("", "_x")
    
    expression12 = workPart.Expressions.CreateSystemExpressionWithUnits("p489_x=-118.719073074713", unit1)
    
    scalar10 = workPart.Scalars.CreateScalarExpression(expression12, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    newsystemname11 = workPart.Expressions.CreateSystemName("", "_y")
    
    expression13 = workPart.Expressions.CreateSystemExpressionWithUnits("p490_y=11.7342228584968", unit1)
    
    scalar11 = workPart.Scalars.CreateScalarExpression(expression13, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    newsystemname12 = workPart.Expressions.CreateSystemName("", "_z")
    
    expression14 = workPart.Expressions.CreateSystemExpressionWithUnits("p491_z=0", unit1)
    
    scalar12 = workPart.Scalars.CreateScalarExpression(expression14, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    point8 = workPart.Points.CreatePoint(scalar10, scalar11, scalar12, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    point8.RemoveViewDependency()
    
    workPart.Points.DeletePoint(point6)
    
    workPart.Points.DeletePoint(point7)
    
    origin1 = NXOpen.Point3d(0.0, 0.0, 0.0)
    vector1 = NXOpen.Vector3d(0.0, 0.0, 1.0)
    direction1 = workPart.Directions.CreateDirection(origin1, vector1, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    direction1.ProtectFromDelete()
    
    axis1 = workPart.Axes.CreateAxis(point8, direction1, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    admMoveFaceBuilder1.Motion.AngularAxis = axis1
    
    admMoveFaceBuilder1.Motion.AngularAxis = axis1
    
    rotMatrix2 = NXOpen.Matrix3x3()
    
    rotMatrix2.Xx = -0.55911553405602687
    rotMatrix2.Xy = 0.58813326570537594
    rotMatrix2.Xz = -0.58437067119079134
    rotMatrix2.Yx = -0.82710078324747116
    rotMatrix2.Yy = -0.34687688490929669
    rotMatrix2.Yz = 0.44224509162571901
    rotMatrix2.Zx = 0.057394371924990709
    rotMatrix2.Zy = 0.73059954043672393
    rotMatrix2.Zz = 0.68038973947655956
    translation2 = NXOpen.Point3d(-102.84963053954674, -84.914450216247815, -159.06460184085347)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix2, translation2, 0.48295939624395512)
    
    admMoveFaceBuilder1.OnApplyPre()
    
    markId2 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "移动面")
    
    theSession.DeleteUndoMark(markId2, None)
    
    markId3 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "移动面")
    
    nXObject1 = admMoveFaceBuilder1.Commit()
    
    theSession.DeleteUndoMark(markId3, None)
    
    theSession.SetUndoMarkName(markId1, "移动面")
    
    expression15 = admMoveFaceBuilder1.Motion.Angle
    admMoveFaceBuilder1.Destroy()
    
    direction1.ReleaseDeleteProtection()
    
    workPart.MeasureManager.SetPartTransientModification()
    
    workPart.Expressions.Delete(expression2)
    
    workPart.MeasureManager.ClearPartTransientModification()
    
    workPart.MeasureManager.SetPartTransientModification()
    
    workPart.Expressions.Delete(expression1)
    
    workPart.MeasureManager.ClearPartTransientModification()
    
    rotMatrix3 = NXOpen.Matrix3x3()
    
    rotMatrix3.Xx = -0.82147285011512383
    rotMatrix3.Xy = 0.34012272068837562
    rotMatrix3.Xz = -0.45771048862275021
    rotMatrix3.Yx = -0.55387654256273866
    rotMatrix3.Yy = -0.66684471869265649
    rotMatrix3.Yz = 0.49853675566647659
    rotMatrix3.Zx = -0.13565814432787821
    rotMatrix3.Zy = 0.6630495124975585
    rotMatrix3.Zz = 0.73618082823058206
    translation3 = NXOpen.Point3d(-149.91044616541035, -61.499309133580766, -188.6059431144177)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix3, translation3, 0.48295939624395512)
    
    # ----------------------------------------------
    #   菜单：工具(T)->自动化(A)->操作记录(J)->停止录制(S)
    # ----------------------------------------------
    
if __name__ == '__main__':
    main()