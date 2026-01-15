# NX 2312
# Journal created by Lenovo on Sun Jan  4 15:45:28 2026 中国标准时间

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
    #   菜单：插入(S)->组合(B)->减去(S)...
    # ----------------------------------------------
    markId1 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "起点")
    
    booleanBuilder1 = workPart.Features.CreateBooleanBuilderUsingCollector(NXOpen.Features.BooleanFeature.Null)
    
    scCollector1 = booleanBuilder1.ToolBodyCollector
    
    scCollector2 = booleanBuilder1.TargetBodyCollector
    
    booleanRegionSelect1 = booleanBuilder1.BooleanRegionSelect
    
    booleanBuilder1.Tolerance = 0.001
    
    booleanBuilder1.Operation = NXOpen.Features.Feature.BooleanType.Subtract
    
    theSession.SetUndoMarkName(markId1, "减去 对话框")
    
    booleanBuilder1.CopyTools = True
    
    booleanBuilder1.CopyTargets = True
    
    scCollector3 = workPart.ScCollectors.CreateCollector()
    
    selectionIntentRuleOptions1 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions1.SetSelectedFromInactive(False)
    
    bodies1 = [NXOpen.Body.Null] * 1 
    body1 = workPart.Bodies.FindObject("EXTRUDE(43)")
    bodies1[0] = body1
    bodyDumbRule1 = workPart.ScRuleFactory.CreateRuleBodyDumb(bodies1, True, selectionIntentRuleOptions1)
    
    selectionIntentRuleOptions1.Dispose()
    rules1 = [None] * 1 
    rules1[0] = bodyDumbRule1
    scCollector3.ReplaceRules(rules1, False)
    
    booleanBuilder1.TargetBodyCollector = scCollector3
    
    selectionIntentRuleOptions2 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions2.SetSelectedFromInactive(False)
    
    bodies2 = [NXOpen.Body.Null] * 2 
    bodies2[0] = body1
    body2 = workPart.Bodies.FindObject("EXTRUDE(42)")
    bodies2[1] = body2
    bodyDumbRule2 = workPart.ScRuleFactory.CreateRuleBodyDumb(bodies2, True, selectionIntentRuleOptions2)
    
    selectionIntentRuleOptions2.Dispose()
    rules2 = [None] * 1 
    rules2[0] = bodyDumbRule2
    scCollector3.ReplaceRules(rules2, False)
    
    booleanBuilder1.TargetBodyCollector = scCollector3
    
    scCollector4 = workPart.ScCollectors.CreateCollector()
    
    selectionIntentRuleOptions3 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions3.SetSelectedFromInactive(False)
    
    bodies3 = [NXOpen.Body.Null] * 1 
    body3 = workPart.Bodies.FindObject("EXTRUDE(44)")
    bodies3[0] = body3
    bodyDumbRule3 = workPart.ScRuleFactory.CreateRuleBodyDumb(bodies3, True, selectionIntentRuleOptions3)
    
    selectionIntentRuleOptions3.Dispose()
    rules3 = [None] * 1 
    rules3[0] = bodyDumbRule3
    scCollector4.ReplaceRules(rules3, False)
    
    booleanBuilder1.ToolBodyCollector = scCollector4
    
    scaleAboutPoint1 = NXOpen.Point3d(5.8034774182902327, -40.856481024760981, 0.0)
    viewCenter1 = NXOpen.Point3d(-5.8034774182896571, 40.856481024761813, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(1.25, scaleAboutPoint1, viewCenter1)
    
    rotMatrix1 = NXOpen.Matrix3x3()
    
    rotMatrix1.Xx = -0.49519770178503586
    rotMatrix1.Xy = -0.8631855583811826
    rotMatrix1.Xz = -0.098437431645600995
    rotMatrix1.Yx = -0.77475372565651812
    rotMatrix1.Yy = 0.38749046129170062
    rotMatrix1.Yz = 0.4996076530531634
    rotMatrix1.Zx = -0.39311054517548522
    rotMatrix1.Zy = 0.32366932849763075
    rotMatrix1.Zz = -0.86064061318399299
    translation1 = NXOpen.Point3d(-17.401536566421843, -25.469426209044656, -110.31355462148717)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix1, translation1, 1.4247025655013124)
    
    selectionIntentRuleOptions4 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions4.SetSelectedFromInactive(False)
    
    bodies4 = [NXOpen.Body.Null] * 2 
    bodies4[0] = body3
    body4 = workPart.Bodies.FindObject("EXTRUDE(45)")
    bodies4[1] = body4
    bodyDumbRule4 = workPart.ScRuleFactory.CreateRuleBodyDumb(bodies4, True, selectionIntentRuleOptions4)
    
    selectionIntentRuleOptions4.Dispose()
    rules4 = [None] * 1 
    rules4[0] = bodyDumbRule4
    scCollector4.ReplaceRules(rules4, False)
    
    booleanBuilder1.ToolBodyCollector = scCollector4
    
    scaleAboutPoint2 = NXOpen.Point3d(56.084805770354663, 3.1570917155502052, 0.0)
    viewCenter2 = NXOpen.Point3d(-56.084805770354073, -3.1570917155491998, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(0.80000000000000004, scaleAboutPoint2, viewCenter2)
    
    rotMatrix2 = NXOpen.Matrix3x3()
    
    rotMatrix2.Xx = -0.36138840956649354
    rotMatrix2.Xy = -0.93226167776648028
    rotMatrix2.Xz = -0.016928721127840652
    rotMatrix2.Yx = 0.38431130708295358
    rotMatrix2.Yy = -0.16546987509187611
    rotMatrix2.Yz = 0.9082535657432137
    rotMatrix2.Zx = -0.84953118640765279
    rotMatrix2.Zy = 0.32172641266315366
    rotMatrix2.Zz = 0.41807759891640234
    translation2 = NXOpen.Point3d(-5.8255964393660591, -36.939530660858622, -148.67510098449907)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix2, translation2, 1.1397620524010499)
    
    scaleAboutPoint3 = NXOpen.Point3d(55.249105022120865, -52.92771405480412, 0.0)
    viewCenter3 = NXOpen.Point3d(-55.249105022120396, 52.927714054805378, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(0.80000000000000004, scaleAboutPoint3, viewCenter3)
    
    markId2 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "减去")
    
    theSession.DeleteUndoMark(markId2, None)
    
    markId3 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "减去")
    
    nXObject1 = booleanBuilder1.Commit()
    
    theSession.DeleteUndoMark(markId3, None)
    
    theSession.SetUndoMarkName(markId1, "减去")
    
    booleanBuilder1.Destroy()
    
    # ----------------------------------------------
    #   菜单：工具(T)->自动化(A)->操作记录(J)->停止录制(S)
    # ----------------------------------------------
    
if __name__ == '__main__':
    main()