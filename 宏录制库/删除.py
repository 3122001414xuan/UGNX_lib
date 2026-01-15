# NX 2312
# Journal created by Lenovo on Wed Jan 14 23:22:08 2026 中国标准时间

#
import math
import NXOpen
import NXOpen.Features
def main() : 

    theSession  = NXOpen.Session.GetSession() #type: NXOpen.Session
    workPart = theSession.Parts.Work
    displayPart = theSession.Parts.Display
    scaleAboutPoint1 = NXOpen.Point3d(-347.77641085680733, 414.08970953712912, 0.0)
    viewCenter1 = NXOpen.Point3d(347.77641085680534, -414.08970953712964, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(1.25, scaleAboutPoint1, viewCenter1)
    
    scaleAboutPoint2 = NXOpen.Point3d(-278.22112868544593, 331.27176762970333, 0.0)
    viewCenter2 = NXOpen.Point3d(278.22112868544417, -331.27176762970385, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(1.25, scaleAboutPoint2, viewCenter2)
    
    scaleAboutPoint3 = NXOpen.Point3d(-222.57690294835692, 265.01741410376275, 0.0)
    viewCenter3 = NXOpen.Point3d(222.57690294835521, -265.0174141037632, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(1.25, scaleAboutPoint3, viewCenter3)
    
    scaleAboutPoint4 = NXOpen.Point3d(-178.06152235868549, 212.01393128300992, 0.0)
    viewCenter4 = NXOpen.Point3d(178.06152235868399, -212.01393128301061, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(1.25, scaleAboutPoint4, viewCenter4)
    
    scaleAboutPoint5 = NXOpen.Point3d(-142.4492178869487, 169.61114502640788, 0.0)
    viewCenter5 = NXOpen.Point3d(142.44921788694705, -169.61114502640856, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(1.25, scaleAboutPoint5, viewCenter5)
    
    scaleAboutPoint6 = NXOpen.Point3d(-113.95937430955905, 135.68891602112623, 0.0)
    viewCenter6 = NXOpen.Point3d(113.95937430955752, -135.68891602112689, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(1.25, scaleAboutPoint6, viewCenter6)
    
    # ----------------------------------------------
    #   菜单：编辑(E)->删除(D)...
    # ----------------------------------------------
    markId1 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Delete")
    
    theSession.UpdateManager.ClearErrorList()
    
    markId2 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Delete")
    
    objects1 = [NXOpen.TaggedObject.Null] * 1 
    brep1 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(253)")
    objects1[0] = brep1
    nErrs1 = theSession.UpdateManager.AddObjectsToDeleteList(objects1)
    
    id1 = theSession.NewestVisibleUndoMark
    
    nErrs2 = theSession.UpdateManager.DoUpdate(id1)
    
    theSession.DeleteUndoMark(markId1, None)
    
    # ----------------------------------------------
    #   菜单：编辑(E)->删除(D)...
    # ----------------------------------------------
    markId3 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Delete")
    
    theSession.UpdateManager.ClearErrorList()
    
    markId4 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Delete")
    
    objects2 = [NXOpen.TaggedObject.Null] * 1 
    brep2 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(255)")
    objects2[0] = brep2
    nErrs3 = theSession.UpdateManager.AddObjectsToDeleteList(objects2)
    
    id2 = theSession.NewestVisibleUndoMark
    
    nErrs4 = theSession.UpdateManager.DoUpdate(id2)
    
    theSession.DeleteUndoMark(markId3, None)
    
    # ----------------------------------------------
    #   菜单：编辑(E)->删除(D)...
    # ----------------------------------------------
    markId5 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Delete")
    
    theSession.UpdateManager.ClearErrorList()
    
    markId6 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Delete")
    
    objects3 = [NXOpen.TaggedObject.Null] * 1 
    brep3 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(251)")
    objects3[0] = brep3
    nErrs5 = theSession.UpdateManager.AddObjectsToDeleteList(objects3)
    
    id3 = theSession.NewestVisibleUndoMark
    
    nErrs6 = theSession.UpdateManager.DoUpdate(id3)
    
    theSession.DeleteUndoMark(markId5, None)
    
    scaleAboutPoint7 = NXOpen.Point3d(-107.00592096185717, 117.04979801964755, 0.0)
    viewCenter7 = NXOpen.Point3d(107.00592096185561, -117.04979801964838, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(1.25, scaleAboutPoint7, viewCenter7)
    
    scaleAboutPoint8 = NXOpen.Point3d(-85.604736769485868, 93.639838415717932, 0.0)
    viewCenter8 = NXOpen.Point3d(85.604736769484305, -93.639838415718771, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(0.80000000000000004, scaleAboutPoint8, viewCenter8)
    
    scaleAboutPoint9 = NXOpen.Point3d(-106.23331503433475, 120.52652469349847, 0.0)
    viewCenter9 = NXOpen.Point3d(106.23331503433317, -120.52652469349931, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(0.80000000000000004, scaleAboutPoint9, viewCenter9)
    
    scaleAboutPoint10 = NXOpen.Point3d(-132.30876508821669, 152.10679198097773, 0.0)
    viewCenter10 = NXOpen.Point3d(132.30876508821515, -152.10679198097844, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(0.80000000000000004, scaleAboutPoint10, viewCenter10)
    
    scaleAboutPoint11 = NXOpen.Point3d(-165.38595636027071, 190.73708835709928, 0.0)
    viewCenter11 = NXOpen.Point3d(165.3859563602692, -190.73708835709988, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(0.80000000000000004, scaleAboutPoint11, viewCenter11)
    
    scaleAboutPoint12 = NXOpen.Point3d(-206.73244545033808, 240.68485437466248, 0.0)
    viewCenter12 = NXOpen.Point3d(206.73244545033654, -240.68485437466316, 0.0)
    workPart.ModelingViews.WorkView.ZoomAboutPoint(0.80000000000000004, scaleAboutPoint12, viewCenter12)
    
    # ----------------------------------------------
    #   菜单：编辑(E)->删除(D)...
    # ----------------------------------------------
    markId7 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "Delete")
    
    theSession.UpdateManager.ClearErrorList()
    
    markId8 = theSession.SetUndoMark(NXOpen.Session.MarkVisibility.Visible, "Delete")
    
    objects4 = [NXOpen.TaggedObject.Null] * 98 
    body1 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(5)")
    objects4[0] = body1
    body2 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(320)")
    objects4[1] = body2
    brep4 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(83)")
    objects4[2] = brep4
    brep5 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(97)")
    objects4[3] = brep5
    body3 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(346)")
    objects4[4] = body3
    body4 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(167)")
    objects4[5] = body4
    brep6 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(13)")
    objects4[6] = brep6
    body5 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(57)")
    objects4[7] = body5
    brep7 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(153)")
    objects4[8] = brep7
    body6 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(189)")
    objects4[9] = body6
    body7 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(281)")
    objects4[10] = body7
    brep8 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(135)")
    objects4[11] = brep8
    body8 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(307)")
    objects4[12] = body8
    brep9 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(151)")
    objects4[13] = brep9
    brep10 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(181)")
    objects4[14] = brep10
    body9 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(153)")
    objects4[15] = body9
    body10 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(149)")
    objects4[16] = body10
    body11 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(11)")
    objects4[17] = body11
    brep11 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(189)")
    objects4[18] = brep11
    brep12 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(197)")
    objects4[19] = brep12
    body12 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(9)")
    objects4[20] = body12
    body13 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(239)")
    objects4[21] = body13
    body14 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(111)")
    objects4[22] = body14
    body15 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(205)")
    objects4[23] = body15
    body16 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(151)")
    objects4[24] = body16
    body17 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(69)")
    objects4[25] = body17
    body18 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(7)")
    objects4[26] = body18
    brep13 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(111)")
    objects4[27] = brep13
    brep14 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(69)")
    objects4[28] = brep14
    body19 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(294)")
    objects4[29] = body19
    body20 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(139)")
    objects4[30] = body20
    body21 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(3)")
    objects4[31] = body21
    brep15 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(121)")
    objects4[32] = brep15
    brep16 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(209)")
    objects4[33] = brep16
    body22 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(197)")
    objects4[34] = body22
    body23 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(137)")
    objects4[35] = body23
    body24 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(135)")
    objects4[36] = body24
    brep17 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(15)")
    objects4[37] = brep17
    body25 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(227)")
    objects4[38] = body25
    body26 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(165)")
    objects4[39] = body26
    body27 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(163)")
    objects4[40] = body27
    brep18 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(123)")
    objects4[41] = brep18
    brep19 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(125)")
    objects4[42] = brep19
    body28 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(1)")
    objects4[43] = body28
    body29 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(225)")
    objects4[44] = body29
    brep20 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(57)")
    objects4[45] = brep20
    body30 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(21)")
    objects4[46] = body30
    body31 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(223)")
    objects4[47] = body31
    body32 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(97)")
    objects4[48] = body32
    brep21 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(137)")
    objects4[49] = brep21
    body33 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(15)")
    objects4[50] = body33
    brep22 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(163)")
    objects4[51] = brep22
    brep23 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(165)")
    objects4[52] = brep23
    body34 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(333)")
    objects4[53] = body34
    body35 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(83)")
    objects4[54] = body35
    body36 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(13)")
    objects4[55] = body36
    body37 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(181)")
    objects4[56] = body37
    body38 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(123)")
    objects4[57] = body38
    body39 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(125)")
    objects4[58] = body39
    body40 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(121)")
    objects4[59] = body40
    body41 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(45)")
    objects4[60] = body41
    body42 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(359)")
    objects4[61] = body42
    brep24 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(139)")
    objects4[62] = brep24
    brep25 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(149)")
    objects4[63] = brep25
    brep26 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(21)")
    objects4[64] = brep26
    body43 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(213)")
    objects4[65] = body43
    brep27 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(167)")
    objects4[66] = brep27
    body44 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(241)")
    objects4[67] = body44
    brep28 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(205)")
    objects4[68] = brep28
    body45 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(268)")
    objects4[69] = body45
    body46 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(211)")
    objects4[70] = body46
    body47 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(209)")
    objects4[71] = body47
    brep29 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(33)")
    objects4[72] = brep29
    brep30 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(45)")
    objects4[73] = brep30
    body48 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(237)")
    objects4[74] = body48
    body49 = workPart.Bodies.FindObject("UNPARAMETERIZED_FEATURE(33)")
    objects4[75] = body49
    brep31 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(1)")
    objects4[76] = brep31
    brep32 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(3)")
    objects4[77] = brep32
    brep33 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(5)")
    objects4[78] = brep33
    brep34 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(7)")
    objects4[79] = brep34
    brep35 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(9)")
    objects4[80] = brep35
    brep36 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(11)")
    objects4[81] = brep36
    brep37 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(211)")
    objects4[82] = brep37
    brep38 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(213)")
    objects4[83] = brep38
    brep39 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(223)")
    objects4[84] = brep39
    brep40 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(225)")
    objects4[85] = brep40
    brep41 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(227)")
    objects4[86] = brep41
    brep42 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(237)")
    objects4[87] = brep42
    brep43 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(239)")
    objects4[88] = brep43
    brep44 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(241)")
    objects4[89] = brep44
    brep45 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(268)")
    objects4[90] = brep45
    brep46 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(281)")
    objects4[91] = brep46
    brep47 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(294)")
    objects4[92] = brep47
    brep48 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(307)")
    objects4[93] = brep48
    brep49 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(320)")
    objects4[94] = brep49
    brep50 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(333)")
    objects4[95] = brep50
    brep51 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(346)")
    objects4[96] = brep51
    brep52 = workPart.Features.FindObject("UNPARAMETERIZED_FEATURE(359)")
    objects4[97] = brep52
    nErrs7 = theSession.UpdateManager.AddObjectsToDeleteList(objects4)
    
    id4 = theSession.NewestVisibleUndoMark
    
    nErrs8 = theSession.UpdateManager.DoUpdate(id4)
    
    theSession.DeleteUndoMark(markId7, None)
    
    # ----------------------------------------------
    #   菜单：工具(T)->自动化(A)->操作记录(J)->停止录制(S)
    # ----------------------------------------------
    
if __name__ == '__main__':
    main()