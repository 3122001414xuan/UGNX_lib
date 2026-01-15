import NXOpen
from .polygon import MyPolygon

class SectionCreator:
    
    def __init__(self, work_part=None):
        # 初始化创建器
        if work_part is None:
            session = NXOpen.Session.GetSession()
            work_part = session.Parts.Work
        self.work_part = work_part
        self.the_session = NXOpen.Session.GetSession()
    #使用MyPolygon创造截面
    def create_section_from_MyPolygon(self, polygon: MyPolygon):
         # 创建截面
        section = self.work_part.Sections.CreateSection(0.00095, 0.001, 0.05)
        section.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyCurves)
        section.AllowSelfIntersection(True)
        section.DistanceTolerance = 0.001
        section.ChainingTolerance = 0.00095

        # 将多边形边添加到截面
        for i, line in enumerate(polygon.edges):
            selectionIntentRuleOptions = self.work_part.ScRuleFactory.CreateRuleOptions()
            selectionIntentRuleOptions.SetSelectedFromInactive(False)
            
            curves = [NXOpen.IBaseCurve.Null] * 1 
            curves[0] = line
            curveDumbRule = self.work_part.ScRuleFactory.CreateRuleBaseCurveDumb(curves, selectionIntentRuleOptions)
            selectionIntentRuleOptions.Dispose()
            rules = [None] * 1 
            rules[0] = curveDumbRule
            helpPoint = NXOpen.Point3d(0.0, 0.0, 0.0)
            section.AddToSection(rules, NXOpen.NXObject.Null, NXOpen.NXObject.Null, NXOpen.NXObject.Null, helpPoint, NXOpen.Section.Mode.Create, False)

        return section
    #使用曲线构造截面
    def create_section_from_curves(self, curves):
        # 创建截面
        section = self.work_part.Sections.CreateSection(0.00095, 0.001, 0.05)
        section.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyCurves)
        section.AllowSelfIntersection(True)
        section.DistanceTolerance = 0.001
        section.ChainingTolerance = 0.00095

        # 将曲线添加到截面
        for i, curve in enumerate(curves):
            selectionIntentRuleOptions = self.work_part.ScRuleFactory.CreateRuleOptions()
            selectionIntentRuleOptions.SetSelectedFromInactive(False)
            
            curves_array = [NXOpen.IBaseCurve.Null] * 1 
            curves_array[0] = curve
            curveDumbRule = self.work_part.ScRuleFactory.CreateRuleBaseCurveDumb(curves_array, selectionIntentRuleOptions)
            selectionIntentRuleOptions.Dispose()
            rules = [None] * 1 
            rules[0] = curveDumbRule
            helpPoint = NXOpen.Point3d(0.0, 0.0, 0.0)
            section.AddToSection(rules, NXOpen.NXObject.Null
                                 , NXOpen.NXObject.Null
                                 , NXOpen.NXObject.Null
                                 , helpPoint
                                 , NXOpen.Section.Mode.Create
                                 , False)

        return section
