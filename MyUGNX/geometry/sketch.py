import NXOpen


# ==================== 草图构建器 ====================
class SketchBuilder:
    def __init__(self, work_part=None):
        if work_part==None:
            session = NXOpen.Session.GetSession()
            work_part = session.Parts.Work
        self.work_part = work_part
        self.session = NXOpen.Session.GetSession()

    def create(self, origin,#草图中心点 
               vX, #草图的一个轴
               vZ, #草图的另一个轴
               ):
        self.session.BeginTaskEnvironment()
        try:
            builder = self.work_part.Sketches.CreateSimpleSketchInPlaceBuilder()
            xform = self.work_part.Xforms.CreateXform(
                origin, vX, vZ,
                NXOpen.SmartObject.UpdateOption.WithinModeling, 1.0
            )
            csys = self.work_part.CoordinateSystems.CreateCoordinateSystem(
                xform, NXOpen.SmartObject.UpdateOption.WithinModeling
            )

            builder.UseWorkPartOrigin = False
            builder.CoordinateSystem = csys
            sketch = builder.Commit()
            builder.Destroy()

            sketch.Activate(NXOpen.Sketch.ViewReorient.TrueValue)
            return sketch

        finally:
            self.session.EndTaskEnvironment()
