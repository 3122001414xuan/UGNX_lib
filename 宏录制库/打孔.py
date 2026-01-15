# NX 2312
# Journal created by Lenovo on Wed Dec 31 10:01:10 2025 中国标准时间

#
import math
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.Preferences
def main() : 

    theSession  = NXOpen.Session.GetSession() #type: NXOpen.Session
    workPart = theSession.Parts.Work
    displayPart = theSession.Parts.Display
    # ----------------------------------------------
    #   菜单：插入(S)->设计特征(E)->孔(H)...
    # ----------------------------------------------
    markId1 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "起点")
    
    holePackageBuilder1 = workPart.Features.CreateHolePackageBuilder(NXOpen.Features.HolePackage.Null)
    
    targetBodies1 = [NXOpen.Body.Null] * 1 
    targetBodies1[0] = NXOpen.Body.Null
    holePackageBuilder1.StartHoleData.BooleanOperation.SetTargetBodies(targetBodies1)
    
    holePackageBuilder1.StartHoleData.BooleanOperation.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract
    
    targetBodies2 = []
    holePackageBuilder1.MiddleHoleData.BooleanOperation.SetTargetBodies(targetBodies2)
    
    holePackageBuilder1.MiddleHoleData.BooleanOperation.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract
    
    targetBodies3 = [NXOpen.Body.Null] * 1 
    targetBodies3[0] = NXOpen.Body.Null
    holePackageBuilder1.EndHoleData.BooleanOperation.SetTargetBodies(targetBodies3)
    
    holePackageBuilder1.EndHoleData.BooleanOperation.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract
    
    holePackageBuilder1.Tolerance = 0.001
    
    holePackageBuilder1.ScrewStandard = "ISO"
    
    holePackageBuilder1.ScrewClearanceHoleDiameter.SetFormula("1.7")
    
    holePackageBuilder1.ScrewClearanceStartChamferOffset.SetFormula("0.2")
    
    holePackageBuilder1.ScrewClearanceEndChamferOffset.SetFormula("0.2")
    
    holePackageBuilder1.MiddleHoleData.HoleDiameter.SetFormula("1.7")
    
    holePackageBuilder1.MiddleHoleData.StartChamferOffset.SetFormula("0.2")
    
    holePackageBuilder1.MiddleHoleData.EndChamferOffset.SetFormula("0.2")
    
    holePackageBuilder1.EndHoleData.HoleDiameter.SetFormula("1.7")
    
    holePackageBuilder1.EndHoleData.ScrewClearanceStartChamferOffset.SetFormula("0.2")
    
    holePackageBuilder1.EndHoleData.ScrewClearanceEndChamferOffset.SetFormula("0.2")
    
    holePackageBuilder1.StartHoleData.HoleDiameter.SetFormula("1.7")
    
    holePackageBuilder1.StartHoleData.StartChamferOffset.SetFormula("0.2")
    
    holePackageBuilder1.StartHoleData.EndChamferOffset.SetFormula("0.2")
    
    holePackageBuilder1.ScrewClearanceHoleDepth.SetFormula("50")
    
    holePackageBuilder1.ThreadSize = "M1.0 x 0.25"
    
    holePackageBuilder1.EndHoleData.ThreadSize = "M1.0 x 0.25"
    
    holePackageBuilder1.ThreadStandard = "Metric Coarse"
    
    holePackageBuilder1.TapDrillDiameter.SetFormula("0.75")
    
    holePackageBuilder1.ThreadedReliefDepth.SetFormula("0.5")
    
    holePackageBuilder1.ThreadedReliefDiameter.SetFormula("1")
    
    holePackageBuilder1.ThreadedReliefChamferOffset.SetFormula("0.08")
    
    holePackageBuilder1.ThreadedStartChamferDiameter.SetFormula("1")
    
    holePackageBuilder1.ThreadedEndChamferDiameter.SetFormula("1")
    
    holePackageBuilder1.ThreadedHoleDepth.SetFormula("2")
    
    holePackageBuilder1.ThreadDepth.SetFormula("1.5")
    
    holePackageBuilder1.EndHoleData.TapDrillDiameter.SetFormula("0.75")
    
    holePackageBuilder1.EndHoleData.ThreadedStartChamferDiameter.SetFormula("1")
    
    holePackageBuilder1.EndHoleData.ThreadedEndChamferDiameter.SetFormula("1")
    
    holePackageBuilder1.EndHoleData.ThreadedReliefDepth.SetFormula("0.5")
    
    holePackageBuilder1.EndHoleData.ThreadedReliefDiameter.SetFormula("1")
    
    holePackageBuilder1.EndHoleData.ThreadedReliefChamferOffset.SetFormula("0.08")
    
    holePackageBuilder1.EndHoleData.HoleDepth.SetFormula("2")
    
    holePackageBuilder1.DrillSizeStandard = "ISO"
    
    holePackageBuilder1.DrillSizeHoleDiameter.SetFormula("0.35")
    
    holePackageBuilder1.DrillSizeStartChamferOffset.SetFormula("0.03")
    
    holePackageBuilder1.DrillSizeEndChamferOffset.SetFormula("0.03")
    
    holePackageBuilder1.DrillSizeHoleDepth.SetFormula("50")
    
    holePackageBuilder1.GeneralTaperedHoleDepth.SetFormula("25")
    
    holePackageBuilder1.NeckChamferEnabled = True
    
    holePackageBuilder1.ScrewClearanceStartChamferEnabled = True
    
    holePackageBuilder1.ScrewClearanceEndChamferEnabled = True
    
    holePackageBuilder1.StartHoleData.StartChamferEnabled = True
    
    holePackageBuilder1.StartHoleData.EndChamferEnabled = True
    
    holePackageBuilder1.MiddleHoleData.StartChamferEnabled = True
    
    holePackageBuilder1.MiddleHoleData.EndChamferEnabled = True
    
    holePackageBuilder1.EndHoleData.ScrewClearanceStartChamferEnabled = True
    
    holePackageBuilder1.EndHoleData.ScrewClearanceEndChamferEnabled = True
    
    holePackageBuilder1.EndHoleData.ThreadedStartChamferEnabled = True
    
    holePackageBuilder1.EndHoleData.ThreadedEndChamferEnabled = True
    
    holePackageBuilder1.ThreadSize = "M10 x 1.5"
    
    holePackageBuilder1.TapDrillDiameter.SetFormula("8.5")
    
    holePackageBuilder1.ThreadedReliefDepth.SetFormula("5")
    
    holePackageBuilder1.ThreadedReliefDiameter.SetFormula("10")
    
    holePackageBuilder1.ThreadedReliefChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.ThreadedStartChamferDiameter.SetFormula("10")
    
    holePackageBuilder1.ThreadedEndChamferDiameter.SetFormula("10")
    
    holePackageBuilder1.ThreadedHoleDepth.SetFormula("20")
    
    holePackageBuilder1.ThreadDepth.SetFormula("15")
    
    holePackageBuilder1.RadialEngageOption = "0.75"
    
    holePackageBuilder1.ThreadedStartChamferEnabled = True
    
    holePackageBuilder1.ThreadedEndChamferEnabled = True
    
    holePackageBuilder1.EndHoleData.ThreadSize = "M10 x 1.5"
    
    holePackageBuilder1.EndHoleData.TapDrillDiameter.SetFormula("8.5")
    
    holePackageBuilder1.EndHoleData.ThreadedStartChamferDiameter.SetFormula("10")
    
    holePackageBuilder1.EndHoleData.ThreadedEndChamferDiameter.SetFormula("10")
    
    holePackageBuilder1.EndHoleData.ThreadedReliefDepth.SetFormula("5")
    
    holePackageBuilder1.EndHoleData.ThreadedReliefDiameter.SetFormula("10")
    
    holePackageBuilder1.EndHoleData.ThreadedReliefChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.EndHoleData.HoleDepth.SetFormula("20")
    
    holePackageBuilder1.EndHoleData.RadialEngageOption = "0.75"
    
    holePackageBuilder1.BooleanOperation.Type = NXOpen.GeometricUtilities.BooleanOperation.BooleanType.Subtract
    
    holePackageBuilder1.ScrewStandard = "ISO"
    
    holePackageBuilder1.ScrewClearanceHoleDiameter.SetFormula("11")
    
    holePackageBuilder1.ScrewClearanceStartChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.ScrewClearanceEndChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.MiddleHoleData.HoleDiameter.SetFormula("11")
    
    holePackageBuilder1.MiddleHoleData.StartChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.MiddleHoleData.EndChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.EndHoleData.HoleDiameter.SetFormula("11")
    
    holePackageBuilder1.EndHoleData.ScrewClearanceStartChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.EndHoleData.ScrewClearanceEndChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.StartHoleData.HoleDiameter.SetFormula("11")
    
    holePackageBuilder1.StartHoleData.StartChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.StartHoleData.EndChamferOffset.SetFormula("0.6")
    
    holePackageBuilder1.ThreadStandard = "Metric Coarse"
    
    holePackageBuilder1.DrillSizeStandard = "ISO"
    
    theSession.SetUndoMarkName(markId1, "孔 对话框")
    
    unit1 = holePackageBuilder1.ThreadedStartChamferDiameter.Units
    
    expression1 = workPart.Expressions.CreateSystemExpressionWithUnits("0", unit1)
    
    holePackageBuilder1.HolePosition.DistanceTolerance = 0.001
    
    holePackageBuilder1.HolePosition.ChainingTolerance = 0.00095
    
    holePackageBuilder1.HolePosition.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyPoints)
    
    holePackageBuilder1.TypeOfHole = NXOpen.Features.HolePackageBuilder.TypesOfHole.Counterbored
    
    scalar1 = workPart.Scalars.CreateScalar(1.0, NXOpen.Scalar.DimensionalityType.NotSet, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    extrude1 = workPart.Features.FindObject("EXTRUDE(6)")
    edge1 = extrude1.FindObject("EDGE * 130 * 140 {(-125,150,272)(-125,0,272)(-125,-150,272) EXTRUDE(6)}")
    point1 = workPart.Points.CreatePoint(edge1, scalar1, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    direction1 = workPart.Directions.CreateDirection(edge1, NXOpen.Sense.Reverse, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    face1 = extrude1.FindObject("FACE 130 {(0,0,272) EXTRUDE(6)}")
    xform1 = workPart.Xforms.CreateXformByPlaneXDirPoint(face1, direction1, point1, NXOpen.SmartObject.UpdateOption.WithinModeling, 0.625, False, False)
    
    cartesianCoordinateSystem1 = workPart.CoordinateSystems.CreateCoordinateSystem(xform1, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    datumCsysBuilder1 = workPart.Features.CreateDatumCsysBuilder(NXOpen.Features.Feature.Null)
    
    datumCsysBuilder1.Csys = cartesianCoordinateSystem1
    
    datumCsysBuilder1.DisplayScaleFactor = 1.25
    
    feature1 = datumCsysBuilder1.CommitFeature()
    
    datumCsysBuilder1.Destroy()
    
    sketchInPlaceBuilder1 = workPart.Sketches.CreateSketchInPlaceBuilder2(NXOpen.Sketch.Null)
    
    sketchInPlaceBuilder1.Csystem = cartesianCoordinateSystem1
    
    sketchInPlaceBuilder1.PlaneOption = NXOpen.Sketch.PlaneOption.Inferred
    
    theSession.Preferences.Sketch.CreateInferredConstraints = False
    
    theSession.Preferences.Sketch.ContinuousAutoDimensioning = False
    
    theSession.Preferences.Sketch.DimensionLabel = NXOpen.Preferences.SketchPreferences.DimensionLabelType.Expression
    
    theSession.Preferences.Sketch.TextSizeFixed = False
    
    theSession.Preferences.Sketch.FixedTextSize = 3.0
    
    theSession.Preferences.Sketch.DisplayParenthesesOnReferenceDimensions = True
    
    theSession.Preferences.Sketch.DisplayReferenceGeometry = False
    
    theSession.Preferences.Sketch.DisplayShadedRegions = True
    
    theSession.Preferences.Sketch.FindMovableObjects = True
    
    theSession.Preferences.Sketch.ConstraintSymbolSize = 3.0
    
    theSession.Preferences.Sketch.DisplayObjectColor = False
    
    theSession.Preferences.Sketch.DisplayObjectName = True
    
    theSession.Preferences.Sketch.EditDimensionOnCreation = True
    
    theSession.Preferences.Sketch.CreateDimensionForTypedValues = True
    
    theSession.Preferences.Sketch.AddRemoteFindingAfterSnap = True
    
    nXObject1 = sketchInPlaceBuilder1.Commit()
    
    sketchInPlaceBuilder1.Destroy()
    
    coordinates1 = NXOpen.Point3d(-27.05832443042766, -24.578465278967343, 272.0)
    point2 = workPart.Points.CreatePoint(coordinates1)
    
    sketch1 = nXObject1
    sketch1.Activate(NXOpen.Sketch.ViewReorient.FalseValue)
    
    theSession.ActiveSketch.AddGeometry(point2)
    
    theSession.ActiveSketch.Preferences.TextSizeMode = NXOpen.Preferences.SketchPreferences.DimensionTextSizeMode.FixedOnScreen
    
    startPoint1 = NXOpen.Point3d(-125.0, -150.0, 272.0)
    endPoint1 = NXOpen.Point3d(-27.05832443042766, -150.0, 272.0)
    line1 = workPart.Curves.CreateLine(startPoint1, endPoint1)
    
    dimObject1_1 = NXOpen.Sketch.DimensionGeometry()
    
    dimObject1_1.Geometry = point2
    dimObject1_1.AssocType = NXOpen.Sketch.AssocType.StartPoint
    dimObject1_1.AssocValue = 0
    dimObject1_1.HelpPoint.X = 0.0
    dimObject1_1.HelpPoint.Y = 0.0
    dimObject1_1.HelpPoint.Z = 0.0
    dimObject1_1.View = NXOpen.NXObject.Null
    dimObject2_1 = NXOpen.Sketch.DimensionGeometry()
    
    infiniteLine1 = theSession.ActiveSketch.FindObject("YAxis")
    dimObject2_1.Geometry = infiniteLine1
    dimObject2_1.AssocType = NXOpen.Sketch.AssocType.StartPoint
    dimObject2_1.AssocValue = 0
    dimObject2_1.HelpPoint.X = 0.0
    dimObject2_1.HelpPoint.Y = 0.0
    dimObject2_1.HelpPoint.Z = 0.0
    dimObject2_1.View = NXOpen.NXObject.Null
    dimOrigin1 = NXOpen.Point3d(-27.05832443042766, -87.289232639483672, 272.0)
    sketchDimensionalConstraint1 = theSession.ActiveSketch.CreateDimension(NXOpen.Sketch.ConstraintType.PerpendicularDim, dimObject1_1, dimObject2_1, dimOrigin1, NXOpen.Expression.Null)
    
    startPoint2 = NXOpen.Point3d(-125.0, -150.0, 272.0)
    endPoint2 = NXOpen.Point3d(-125.0, -24.578465278967343, 272.0)
    line2 = workPart.Curves.CreateLine(startPoint2, endPoint2)
    
    dimObject1_2 = NXOpen.Sketch.DimensionGeometry()
    
    dimObject1_2.Geometry = point2
    dimObject1_2.AssocType = NXOpen.Sketch.AssocType.StartPoint
    dimObject1_2.AssocValue = 0
    dimObject1_2.HelpPoint.X = 0.0
    dimObject1_2.HelpPoint.Y = 0.0
    dimObject1_2.HelpPoint.Z = 0.0
    dimObject1_2.View = NXOpen.NXObject.Null
    dimObject2_2 = NXOpen.Sketch.DimensionGeometry()
    
    infiniteLine2 = theSession.ActiveSketch.FindObject("XAxis")
    dimObject2_2.Geometry = infiniteLine2
    dimObject2_2.AssocType = NXOpen.Sketch.AssocType.StartPoint
    dimObject2_2.AssocValue = 0
    dimObject2_2.HelpPoint.X = 0.0
    dimObject2_2.HelpPoint.Y = 0.0
    dimObject2_2.HelpPoint.Z = 0.0
    dimObject2_2.View = NXOpen.NXObject.Null
    dimOrigin2 = NXOpen.Point3d(-76.02916221521383, -24.578465278967343, 272.0)
    sketchDimensionalConstraint2 = theSession.ActiveSketch.CreateDimension(NXOpen.Sketch.ConstraintType.PerpendicularDim, dimObject1_2, dimObject2_2, dimOrigin2, NXOpen.Expression.Null)
    
    theSession.ActiveSketch.UpdateDimensionDisplay()
    
    theSession.ActiveSketch.ShowDimensions()
    
    theSession.ActiveSketch.Update()
    
    sketchFindMovableObjectsBuilder1 = workPart.Sketches.CreateFindMovableObjectsBuilder()
    
    nXObject2 = sketchFindMovableObjectsBuilder1.Commit()
    
    sketchFindMovableObjectsBuilder1.Destroy()
    
    theSession.ActiveSketch.Deactivate(NXOpen.Sketch.ViewReorient.FalseValue, NXOpen.Sketch.UpdateLevel.SketchOnly)
    
    markId2 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, None)
    
    features1 = [NXOpen.Features.Feature.Null] * 1 
    sketchFeature1 = workPart.Features.FindObject("SKETCH(179)")
    features1[0] = sketchFeature1
    featurePointsRule1 = workPart.ScRuleFactory.CreateRuleFeaturePoints(features1, NXOpen.DisplayableObject.Null)
    
    holePackageBuilder1.HolePosition.AllowSelfIntersection(True)
    
    holePackageBuilder1.HolePosition.AllowDegenerateCurves(False)
    
    rules1 = [None] * 1 
    rules1[0] = featurePointsRule1
    helpPoint1 = NXOpen.Point3d(0.0, 0.0, 0.0)
    holePackageBuilder1.HolePosition.AddToSection(rules1, NXOpen.NXObject.Null, NXOpen.NXObject.Null, NXOpen.NXObject.Null, helpPoint1, NXOpen.Section.Mode.Create, False)
    
    theSession.DeleteUndoMark(markId2, None)
    
    refs1 = holePackageBuilder1.HolePosition.EvaluateAndAskOutputEntities()
    
    scCollector1 = holePackageBuilder1.BooleanOperation.GetTargetBodiesCollector()
    
    rules2 = []
    scCollector1.ReplaceRules(rules2, False)
    
    selectionIntentRuleOptions1 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions1.SetSelectedFromInactive(False)
    
    bodies1 = [NXOpen.Body.Null] * 1 
    body1 = workPart.Bodies.FindObject("EXTRUDE(6)")
    bodies1[0] = body1
    bodyDumbRule1 = workPart.ScRuleFactory.CreateRuleBodyDumb(bodies1, True, selectionIntentRuleOptions1)
    
    selectionIntentRuleOptions1.Dispose()
    rules3 = [None] * 1 
    rules3[0] = bodyDumbRule1
    scCollector1.ReplaceRules(rules3, False)
    
    rotMatrix1 = NXOpen.Matrix3x3()
    
    rotMatrix1.Xx = -0.14643515648145783
    rotMatrix1.Xy = 0.98866538377857016
    rotMatrix1.Xz = -0.033128595868651259
    rotMatrix1.Yx = -0.21116657987463927
    rotMatrix1.Yy = 0.0014760311223172163
    rotMatrix1.Yz = 0.97744897405244313
    rotMatrix1.Zx = 0.96641886389406972
    rotMatrix1.Zy = 0.15012854575364193
    rotMatrix1.Zz = 0.20855694488460177
    translation1 = NXOpen.Point3d(2.6199762226912897, -127.01629575770554, 52.012809225880289)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix1, translation1, 0.91180964192083336)
    
    coordinates2 = NXOpen.Point3d(125.0, -2.5205797264877816, 272.0)
    point3 = workPart.Points.CreatePoint(coordinates2)
    
    sketch1.Activate(NXOpen.Sketch.ViewReorient.FalseValue)
    
    theSession.ActiveSketch.AddGeometry(point3)
    
    theSession.ActiveSketch.Preferences.TextSizeMode = NXOpen.Preferences.SketchPreferences.DimensionTextSizeMode.FixedOnScreen
    
    startPoint3 = line1.StartPoint
    
    endPoint3 = line1.EndPoint
    
    endPoint4 = NXOpen.Point3d(125.0, -150.0, 272.0)
    line1.SetEndPoint(endPoint4)
    
    dimObject1_3 = NXOpen.Sketch.DimensionGeometry()
    
    dimObject1_3.Geometry = point3
    dimObject1_3.AssocType = NXOpen.Sketch.AssocType.StartPoint
    dimObject1_3.AssocValue = 0
    dimObject1_3.HelpPoint.X = 0.0
    dimObject1_3.HelpPoint.Y = 0.0
    dimObject1_3.HelpPoint.Z = 0.0
    dimObject1_3.View = NXOpen.NXObject.Null
    dimObject2_3 = NXOpen.Sketch.DimensionGeometry()
    
    dimObject2_3.Geometry = infiniteLine1
    dimObject2_3.AssocType = NXOpen.Sketch.AssocType.StartPoint
    dimObject2_3.AssocValue = 0
    dimObject2_3.HelpPoint.X = 0.0
    dimObject2_3.HelpPoint.Y = 0.0
    dimObject2_3.HelpPoint.Z = 0.0
    dimObject2_3.View = NXOpen.NXObject.Null
    dimOrigin3 = NXOpen.Point3d(125.0, -76.260289863243884, 272.0)
    sketchDimensionalConstraint3 = theSession.ActiveSketch.CreateDimension(NXOpen.Sketch.ConstraintType.PerpendicularDim, dimObject1_3, dimObject2_3, dimOrigin3, NXOpen.Expression.Null)
    
    startPoint4 = line2.StartPoint
    
    endPoint5 = line2.EndPoint
    
    endPoint6 = NXOpen.Point3d(-125.0, -2.5205797264877674, 272.0)
    line2.SetEndPoint(endPoint6)
    
    dimObject1_4 = NXOpen.Sketch.DimensionGeometry()
    
    dimObject1_4.Geometry = point3
    dimObject1_4.AssocType = NXOpen.Sketch.AssocType.StartPoint
    dimObject1_4.AssocValue = 0
    dimObject1_4.HelpPoint.X = 0.0
    dimObject1_4.HelpPoint.Y = 0.0
    dimObject1_4.HelpPoint.Z = 0.0
    dimObject1_4.View = NXOpen.NXObject.Null
    dimObject2_4 = NXOpen.Sketch.DimensionGeometry()
    
    dimObject2_4.Geometry = infiniteLine2
    dimObject2_4.AssocType = NXOpen.Sketch.AssocType.StartPoint
    dimObject2_4.AssocValue = 0
    dimObject2_4.HelpPoint.X = 0.0
    dimObject2_4.HelpPoint.Y = 0.0
    dimObject2_4.HelpPoint.Z = 0.0
    dimObject2_4.View = NXOpen.NXObject.Null
    dimOrigin4 = NXOpen.Point3d(0.0, -2.5205797264877745, 272.0)
    sketchDimensionalConstraint4 = theSession.ActiveSketch.CreateDimension(NXOpen.Sketch.ConstraintType.PerpendicularDim, dimObject1_4, dimObject2_4, dimOrigin4, NXOpen.Expression.Null)
    
    theSession.ActiveSketch.UpdateDimensionDisplay()
    
    theSession.ActiveSketch.ShowDimensions()
    
    theSession.ActiveSketch.Update()
    
    sketchFindMovableObjectsBuilder2 = workPart.Sketches.CreateFindMovableObjectsBuilder()
    
    nXObject3 = sketchFindMovableObjectsBuilder2.Commit()
    
    sketchFindMovableObjectsBuilder2.Destroy()
    
    theSession.ActiveSketch.Deactivate(NXOpen.Sketch.ViewReorient.FalseValue, NXOpen.Sketch.UpdateLevel.SketchOnly)
    
    refs2 = holePackageBuilder1.HolePosition.EvaluateAndAskOutputEntities()
    
    holePackageBuilder1.ProjectionDirection.ProjectDirectionMethod = NXOpen.GeometricUtilities.ProjectionOptions.DirectionType.Vector
    
    direction2 = holePackageBuilder1.ProjectionDirection.ProjectVector
    
    holePackageBuilder1.ProjectionDirection.ProjectVector = direction2
    
    objects1 = [NXOpen.DisplayableObject.Null] * 2 
    objects1[0] = line2
    objects1[1] = line1
    theSession.DisplayManager.BlankObjects(objects1)
    
    nErrs1 = theSession.UpdateManager.AddToDeleteList(line2)
    
    nErrs2 = theSession.UpdateManager.AddToDeleteList(line1)
    
    nErrs3 = theSession.UpdateManager.AddToDeleteList(direction2)
    
    extrude2 = workPart.Features.FindObject("EXTRUDE(4)")
    face2 = extrude2.FindObject("FACE 160 {(125,0,141) EXTRUDE(4)}")
    direction3 = workPart.Directions.CreateDirection(face2, NXOpen.Sense.Forward, NXOpen.SmartObject.UpdateOption.WithinModeling)
    
    holePackageBuilder1.ProjectionDirection.ProjectVector = direction3
    
    holePackageBuilder1.ProjectionDirection.ProjectDirectionMethod = NXOpen.GeometricUtilities.ProjectionOptions.DirectionType.FaceNormal
    
    holePackageBuilder1.ProjectionDirection.ProjectVector = NXOpen.Direction.Null
    
    rotMatrix2 = NXOpen.Matrix3x3()
    
    rotMatrix2.Xx = 0.42040477633078288
    rotMatrix2.Xy = 0.90551546571111463
    rotMatrix2.Xz = -0.057459249875422232
    rotMatrix2.Yx = 0.2128418890626447
    rotMatrix2.Yy = -0.036859716437785822
    rotMatrix2.Yz = 0.97639115704945201
    rotMatrix2.Zx = 0.88201936163472039
    rotMatrix2.Zy = -0.4227092412783367
    rotMatrix2.Zz = -0.2082276231420378
    translation2 = NXOpen.Point3d(0.54396580589586963, -130.90051310020291, 109.49730574896702)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix2, translation2, 0.91180964192083336)
    
    markId3 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "孔")
    
    theSession.DeleteUndoMark(markId3, None)
    
    markId4 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "孔")
    
    holePackageBuilder1.ParentFeatureInternal = True
    
    holePackageBuilder1.StartHoleData.ScrewType = "General Screw Clearance"
    
    holePackageBuilder1.StartHoleData.ScrewSize = "M10"
    
    holePackageBuilder1.StartHoleData.FitOption = "Normal (H13)"
    
    holePackageBuilder1.MiddleHoleData.FitOption = "Normal (H13)"
    
    holePackageBuilder1.EndHoleData.FitOption = "Normal (H13)"
    
    nXObject4 = holePackageBuilder1.Commit()
    
    theSession.DeleteUndoMark(markId4, None)
    
    theSession.SetUndoMarkName(markId1, "孔")
    
    expression2 = holePackageBuilder1.GeneralTipAngle
    expression3 = holePackageBuilder1.GeneralCounterboreHoleDiameter
    expression4 = holePackageBuilder1.GeneralCounterboreHoleDepth
    expression5 = holePackageBuilder1.GeneralCounterboreDiameter
    expression6 = holePackageBuilder1.GeneralCounterboreDepth
    expression7 = holePackageBuilder1.CustomStartChamferOffset
    expression8 = holePackageBuilder1.CustomStartChamferAngle
    expression9 = holePackageBuilder1.CustomNeckChamferOffset
    expression10 = holePackageBuilder1.CustomNeckChamferAngle
    expression11 = holePackageBuilder1.CustomEndChamferOffset
    expression12 = holePackageBuilder1.CustomEndChamferAngle
    holePackageBuilder1.Destroy()
    
    workPart.MeasureManager.SetPartTransientModification()
    
    workPart.Expressions.Delete(expression1)
    
    workPart.MeasureManager.ClearPartTransientModification()
    
    rotMatrix3 = NXOpen.Matrix3x3()
    
    rotMatrix3.Xx = 0.29416371566808347
    rotMatrix3.Xy = 0.95445651511688911
    rotMatrix3.Xz = -0.049804308400664146
    rotMatrix3.Yx = -0.037658468183671648
    rotMatrix3.Yy = 0.063644274947823432
    rotMatrix3.Yz = 0.99726187435418434
    rotMatrix3.Zx = 0.9550128523524779
    rotMatrix3.Zy = -0.29148270449082814
    rotMatrix3.Zz = 0.054665206706878931
    translation3 = NXOpen.Point3d(-0.49710623467123005, -133.73893065364652, 73.743880889514344)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix3, translation3, 0.91180964192083336)
    
    # ----------------------------------------------
    #   菜单：工具(T)->自动化(A)->操作记录(J)->停止录制(S)
    # ----------------------------------------------
    
if __name__ == '__main__':
    main()