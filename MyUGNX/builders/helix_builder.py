import NXOpen
from ..nx_linalg import *
# ==================== 螺旋线构造器 ====================
class HelixBuilder:
    def __init__(self, work_part,lcs: LCS=LCS()):
        self.work_part = work_part
        self.lcs = lcs
        self.feature=None
        self.curve=None

    def create(
        self,
        radius,#螺旋半径
        pitch,#螺距
        turns,#螺旋圈数
        center: CoordInput = (0.0, 0.0, 0.0),
    ):
        center = VectorUtils.to_vec3(center)
        origin = self.lcs.origin
        x_axis = self.lcs.x_axis
        y_axis = self.lcs.y_axis
        builder = self.work_part.Features.CreateHelixBuilder(
            NXOpen.Features.Helix.Null
        )
        try:
            builder.OrientationOption = (
                NXOpen.Features.HelixBuilder.OrientationOptions.Specified
            )
            builder.SizeOption = (
                NXOpen.Features.HelixBuilder.SizeOptions.Radius
            )
            builder.SizeLaw.Value.SetFormula(str(radius))
            builder.PitchLaw.Value.SetFormula(str(pitch))
            builder.LengthMethod = (
                NXOpen.Features.HelixBuilder.LengthMethods.Turns
            )
            builder.Turns.SetFormula(str(turns))

            xform = self.work_part.Xforms.CreateXform(
                VectorUtils.from_vec3_to_nx_point(origin+center),
                VectorUtils.from_vec3_to_nx_vector(x_axis),
                VectorUtils.from_vec3_to_nx_vector(y_axis),
                NXOpen.SmartObject.UpdateOption.WithinModeling,
                1.0
            )
            csys = self.work_part.CoordinateSystems.CreateCoordinateSystem(
                xform, NXOpen.SmartObject.UpdateOption.WithinModeling
            )
            builder.CoordinateSystem = csys

            feature = builder.Commit()
            curve = feature.GetEntities()[0]
            self.feature = feature
            self.curve = curve
            return feature
        finally:
            builder.Destroy()

    def get_curve(self):
        return self.curve