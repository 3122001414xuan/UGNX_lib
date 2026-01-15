import NXOpen
import math


def MyPrint(text):
    session = NXOpen.Session.GetSession()
    lw = session.ListingWindow
    lw.Open()
    lw.WriteLine(str(text))


# --- 创建圆（用 CreateArc，0~2π 即为完整圆） ---
def create_full_circle(work_part, center_xyz, radius):
    center = NXOpen.Point3d(center_xyz[0], center_xyz[1], center_xyz[2])

    x_dir = NXOpen.Vector3d(1.0, 0.0, 0.0)
    y_dir = NXOpen.Vector3d(0.0, 1.0, 0.0)

    circle = work_part.Curves.CreateArc(
        center,
        x_dir,
        y_dir,
        radius,
        0.0,
        2.0 * math.pi
    )
    return circle


# --- SectionCreator（最小版，只处理简单曲线） ---
def create_section_from_curve(work_part, curve):
    section = work_part.Sections.CreateSection(0.001, 0.001, 0.05)
    section.SetAllowedEntityTypes(NXOpen.Section.AllowTypes.OnlyCurves)

    rule_opts = work_part.ScRuleFactory.CreateRuleOptions()
    rule_opts.SetSelectedFromInactive(False)

    rule = work_part.ScRuleFactory.CreateRuleBaseCurveDumb([curve], rule_opts)
    rule_opts.Dispose()

    help_pt = NXOpen.Point3d(0.0, 0.0, 0.0)

    section.AddToSection(
        [rule],
        NXOpen.NXObject.Null,
        NXOpen.NXObject.Null,
        NXOpen.NXObject.Null,
        help_pt,
        NXOpen.Section.Mode.Create,
        False
    )
    rule.Dispose()

    return section


# --- Loft（通过两个 Section 生成实体） ---
def loft_two_sections(work_part, sec1, sec2):
    builder = work_part.Features.CreateThroughCurvesBuilder(None)

    builder.SectionsList.Append(sec1)
    builder.SectionsList.Append(sec2)

    builder.PatchType = builder.PatchTypes.Multiple
    builder.BodyPreference = builder.BodyPreferenceTypes.Solid

    feature = builder.CommitFeature()
    builder.Destroy()

    return feature


# --- 测试：圆台 ---
def create_conical_frustum(bottom_r, top_r, height, bottom_center=(0.0, 0.0, 0.0), top_center=None):
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    # 如果未指定顶圆坐标，则基于底圆坐标和高度计算（保持原逻辑）
    if top_center is None:
        top_center = (bottom_center[0], bottom_center[1], bottom_center[2] + height)

    # 1) 创建两个圆 (坐标已参数化)
    circle_bottom = create_full_circle(work_part, bottom_center, bottom_r)

    # 注意：此处保留了你原代码中的 bottom_r+5 (未改为 top_r)
    circle_top = create_full_circle(work_part, top_center, top_r)

    # 2) 曲线 → Section
    sec_bottom = create_section_from_curve(work_part, circle_bottom)
    sec_top = create_section_from_curve(work_part, circle_top)

    # 3) Loft → 实体
    frustum = loft_two_sections(work_part, sec_bottom, sec_top)

    return frustum


if __name__ == "__main__":
  
    create_conical_frustum(25.0, 45.0, 26.0,
    bottom_center = (0.0, 0.0, 20.0),
    )