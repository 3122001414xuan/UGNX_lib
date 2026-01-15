# NX 2312
# Journal created by Lenovo on Sun Jan  4 16:37:53 2026 中国标准时间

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
    #   菜单：插入(S)->组合(B)->合并(U)...
    # ----------------------------------------------
    markId1 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "起点")
    
    booleanBuilder1 = workPart.Features.CreateBooleanBuilderUsingCollector(NXOpen.Features.BooleanFeature.Null)
    
    scCollector1 = booleanBuilder1.ToolBodyCollector
    
    scCollector2 = booleanBuilder1.TargetBodyCollector
    
    booleanRegionSelect1 = booleanBuilder1.BooleanRegionSelect
    
    booleanBuilder1.Tolerance = 0.001
    
    scCollector3 = booleanBuilder1.TargetBodyCollector
    
    booleanBuilder1.Operation = NXOpen.Features.Feature.BooleanType.Unite
    
    theSession.SetUndoMarkName(markId1, "合并 对话框")
    
    scCollector4 = workPart.ScCollectors.CreateCollector()
    
    selectionIntentRuleOptions1 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions1.SetSelectedFromInactive(False)
    
    bodies1 = [NXOpen.Body.Null] * 1 
    body1 = workPart.Bodies.FindObject("EXTRUDE(68)")
    bodies1[0] = body1
    bodyDumbRule1 = workPart.ScRuleFactory.CreateRuleBodyDumb(bodies1, True, selectionIntentRuleOptions1)
    
    selectionIntentRuleOptions1.Dispose()
    rules1 = [None] * 1 
    rules1[0] = bodyDumbRule1
    scCollector4.ReplaceRules(rules1, False)
    
    booleanBuilder1.TargetBodyCollector = scCollector4
    
    targets1 = [NXOpen.TaggedObject.Null] * 1 
    targets1[0] = body1
    booleanRegionSelect1.AssignTargets(targets1)
    
    scCollector5 = workPart.ScCollectors.CreateCollector()
    
    selectionIntentRuleOptions2 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions2.SetSelectedFromInactive(False)
    
    bodies2 = [NXOpen.Body.Null] * 1 
    body2 = workPart.Bodies.FindObject("EXTRUDE(72)")
    bodies2[0] = body2
    bodyDumbRule2 = workPart.ScRuleFactory.CreateRuleBodyDumb(bodies2, True, selectionIntentRuleOptions2)
    
    selectionIntentRuleOptions2.Dispose()
    rules2 = [None] * 1 
    rules2[0] = bodyDumbRule2
    scCollector5.ReplaceRules(rules2, False)
    
    booleanBuilder1.ToolBodyCollector = scCollector5
    
    targets2 = [NXOpen.TaggedObject.Null] * 1 
    targets2[0] = body1
    booleanRegionSelect1.AssignTargets(targets2)
    
    selectionIntentRuleOptions3 = workPart.ScRuleFactory.CreateRuleOptions()
    
    selectionIntentRuleOptions3.SetSelectedFromInactive(False)
    
    bodies3 = [NXOpen.Body.Null] * 2 
    bodies3[0] = body2
    body3 = workPart.Bodies.FindObject("EXTRUDE(71)")
    bodies3[1] = body3
    bodyDumbRule3 = workPart.ScRuleFactory.CreateRuleBodyDumb(bodies3, True, selectionIntentRuleOptions3)
    
    selectionIntentRuleOptions3.Dispose()
    rules3 = [None] * 1 
    rules3[0] = bodyDumbRule3
    scCollector5.ReplaceRules(rules3, False)
    
    booleanBuilder1.ToolBodyCollector = scCollector5
    
    targets3 = [NXOpen.TaggedObject.Null] * 1 
    targets3[0] = body1
    booleanRegionSelect1.AssignTargets(targets3)
    
    rotMatrix1 = NXOpen.Matrix3x3()
    
    rotMatrix1.Xx = -0.22041993185284475
    rotMatrix1.Xy = -0.97386998101548017
    rotMatrix1.Xz = -0.054702044924276126
    rotMatrix1.Yx = 0.52720749233211173
    rotMatrix1.Yy = -0.16613339219981918
    rotMatrix1.Yz = 0.83333784026952107
    rotMatrix1.Zx = -0.82065054296629592
    rotMatrix1.Zy = 0.15484494203263735
    rotMatrix1.Zz = 0.55005066153585669
    translation1 = NXOpen.Point3d(-36.716281253179602, -31.216174191029978, -130.09602184553131)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix1, translation1, 2.2260977585958002)
    
    markId2 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "合并")
    
    nXObject1 = booleanBuilder1.Commit()
    
    theSession.UndoToMark(markId2, None)
    
    theSession.DeleteUndoMark(markId2, None)
    
    booleanBuilder1.CopyTools = True
    
    booleanBuilder1.CopyTargets = True
    
    markId3 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "合并")
    
    theSession.DeleteUndoMark(markId3, None)
    
    markId4 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "合并")
    
    nXObject2 = booleanBuilder1.Commit()
    
    theSession.DeleteUndoMark(markId4, None)
    
    theSession.SetUndoMarkName(markId1, "合并")
    
    booleanBuilder1.Destroy()
    
    rotMatrix2 = NXOpen.Matrix3x3()
    
    rotMatrix2.Xx = -0.20006673793488411
    rotMatrix2.Xy = -0.97748129337999035
    rotMatrix2.Xz = -0.067109026697437901
    rotMatrix2.Yx = 0.73192027169597229
    rotMatrix2.Yy = -0.19463807975588229
    rotMatrix2.Yz = 0.65299979616339965
    rotMatrix2.Zx = -0.65135705742134431
    rotMatrix2.Zy = 0.08152508203691361
    rotMatrix2.Zz = 0.75437897952307997
    translation2 = NXOpen.Point3d(-36.344071799984754, -25.806032867846305, -136.22587138514808)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix2, translation2, 2.2260977585958002)
    
    scaleAboutPoint1 = NXOpen.Point3d(-1.9016834804249225, 0.83198652268661333, 0.0)
    viewCenter1 = NXOpen.Point3d(1.9016834804255929, -0.83198652268554074, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(0.80000000000000004, scaleAboutPoint1, viewCenter1)
    
    markId5 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Hide")
    
    objects1 = [NXOpen.DisplayableObject.Null] * 1 
    body4 = workPart.Bodies.FindObject("UNITE(73)")
    objects1[0] = body4
    theSession.DisplayManager.BlankObjects(objects1)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    markId6 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Show")
    
    objects2 = [NXOpen.DisplayableObject.Null] * 1 
    objects2[0] = body4
    theSession.DisplayManager.ShowObjects(objects2, NXOpen.DisplayManager.LayerSetting.ChangeLayerToSelectable)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.ShowOnly)
    
    markId7 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Hide")
    
    objects3 = [NXOpen.DisplayableObject.Null] * 1 
    objects3[0] = body2
    theSession.DisplayManager.BlankObjects(objects3)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    markId8 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Hide")
    
    objects4 = [NXOpen.DisplayableObject.Null] * 1 
    objects4[0] = body3
    theSession.DisplayManager.BlankObjects(objects4)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    markId9 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Hide")
    
    objects5 = [NXOpen.DisplayableObject.Null] * 1 
    objects5[0] = body1
    theSession.DisplayManager.BlankObjects(objects5)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    rotMatrix3 = NXOpen.Matrix3x3()
    
    rotMatrix3.Xx = 0.33529910270850966
    rotMatrix3.Xy = -0.94124192737453305
    rotMatrix3.Xz = -0.040474014813753886
    rotMatrix3.Yx = -0.025047612985365821
    rotMatrix3.Yy = -0.051852019775229276
    rotMatrix3.Yz = 0.99834061578650057
    rotMatrix3.Zx = -0.94177870479566916
    rotMatrix3.Zy = -0.33372893521165503
    rotMatrix3.Zz = -0.040961799226736581
    translation3 = NXOpen.Point3d(-37.6185430266016, -35.958260825867875, -112.3656480226536)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix3, translation3, 1.7808782068766402)
    
    scaleAboutPoint2 = NXOpen.Point3d(-90.627103364016023, 48.433501142081383, 0.0)
    viewCenter2 = NXOpen.Point3d(90.627103364016691, -48.433501142080317, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(0.80000000000000004, scaleAboutPoint2, viewCenter2)
    
    markId10 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Hide")
    
    objects6 = [NXOpen.DisplayableObject.Null] * 1 
    objects6[0] = body4
    theSession.DisplayManager.BlankObjects(objects6)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    markId11 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Show")
    
    objects7 = [NXOpen.DisplayableObject.Null] * 1 
    objects7[0] = body4
    theSession.DisplayManager.ShowObjects(objects7, NXOpen.DisplayManager.LayerSetting.ChangeLayerToSelectable)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.ShowOnly)
    
    markId12 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Hide")
    
    objects8 = [NXOpen.DisplayableObject.Null] * 1 
    objects8[0] = body4
    theSession.DisplayManager.BlankObjects(objects8)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    markId13 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Show")
    
    objects9 = [NXOpen.DisplayableObject.Null] * 1 
    objects9[0] = body2
    theSession.DisplayManager.ShowObjects(objects9, NXOpen.DisplayManager.LayerSetting.ChangeLayerToSelectable)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.ShowOnly)
    
    markId14 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Hide")
    
    objects10 = [NXOpen.DisplayableObject.Null] * 1 
    objects10[0] = body2
    theSession.DisplayManager.BlankObjects(objects10)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    markId15 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Show")
    
    objects11 = [NXOpen.DisplayableObject.Null] * 1 
    objects11[0] = body1
    theSession.DisplayManager.ShowObjects(objects11, NXOpen.DisplayManager.LayerSetting.ChangeLayerToSelectable)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.ShowOnly)
    
    markId16 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Hide")
    
    objects12 = [NXOpen.DisplayableObject.Null] * 1 
    objects12[0] = body1
    theSession.DisplayManager.BlankObjects(objects12)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    markId17 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Show")
    
    objects13 = [NXOpen.DisplayableObject.Null] * 1 
    objects13[0] = body1
    theSession.DisplayManager.ShowObjects(objects13, NXOpen.DisplayManager.LayerSetting.ChangeLayerToSelectable)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.ShowOnly)
    
    rotMatrix4 = NXOpen.Matrix3x3()
    
    rotMatrix4.Xx = 0.39372186657464836
    rotMatrix4.Xy = -0.91873336101742142
    rotMatrix4.Xz = -0.030201045256892933
    rotMatrix4.Yx = 0.4035471776624252
    rotMatrix4.Yy = 0.14323342829609564
    rotMatrix4.Yz = 0.90367796278278656
    rotMatrix4.Zx = -0.82591329277453385
    rotMatrix4.Zy = -0.36798532086508789
    rotMatrix4.Zz = 0.42714638760751739
    translation4 = NXOpen.Point3d(-60.788967345448718, -19.11675289016199, -135.77105736436636)
    workPart.ModelingViews.WorkView.SetRotationTranslationScale(rotMatrix4, translation4, 1.4247025655013124)
    
    markId18 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Hide")
    
    objects14 = [NXOpen.DisplayableObject.Null] * 1 
    objects14[0] = body1
    theSession.DisplayManager.BlankObjects(objects14)
    
    workPart.ModelingViews.WorkView.FitAfterShowOrHide(NXOpen.View.ShowOrHideType.HideOnly)
    
    # ----------------------------------------------
    #   菜单：工具(T)->自动化(A)->操作记录(J)->停止录制(S)
    # ----------------------------------------------
    
if __name__ == '__main__':
    main()