# -*- coding: utf-8 -*-
import math
import NXOpen
import NXOpen.Features
import NXOpen.GeometricUtilities
import NXOpen.BlockStyler

# 螺丝规格参数表
SCREW_SPECS = {
    "M3": {"H": 5.5, "T": 3, "SW": 2.5, "B": 50, "M": 3},
    "M4": {"H": 7, "T": 4, "SW": 3, "B": 50, "M": 4},
    "M5": {"H": 8.5, "T": 5, "SW": 4, "B": 30, "M": 5},
    "M6": {"H": 10, "T": 6, "SW": 5, "B": 30, "M": 6},
    "M8": {"H": 13, "T": 8, "SW": 6, "B": 35, "M": 8},
    "M10": {"H": 16, "T": 10, "SW": 8, "B": 40, "M": 10},
    "M12": {"H": 18, "T": 12, "SW": 10, "B": 50, "M": 12},
    "M14": {"H": 21, "T": 14, "SW": 12, "B": 60, "M": 14},
    "M16": {"H": 24, "T": 16, "SW": 14, "B": 60, "M": 16},
    "M20": {"H": 30, "T": 20, "SW": 17, "B": 70, "M": 20},
    "M24": {"H": 36, "T": 24, "SW": 19, "B": 85, "M": 24},
    "M27": {"H": 40, "T": 27, "SW": 19, "B": 90, "M": 27},
    "M30": {"H": 45, "T": 30, "SW": 22, "B": 100, "M": 30},
    "M36": {"H": 54, "T": 36, "SW": 27, "B": 110, "M": 36}
}


# ==================== 添加EdgeBlendTool类 ====================
class EdgeBlendTool:
    """EdgeBlendTool 工具类，用于对边进行圆角处理"""

    def __init__(self, work_part):
        self.work_part = work_part

    def blend_edges(self, edges, radius):
        """核心倒角方法：对指定的边进行圆角处理"""
        if not edges:
            return None

        # 创建倒角构建器
        builder = self.work_part.Features.CreateEdgeBlendBuilder(NXOpen.Features.Feature.Null)
        try:
            # 创建边收集器
            collector = self.work_part.ScCollectors.CreateCollector()
            rules = []

            for edge in edges:
                opt = self.work_part.ScRuleFactory.CreateRuleOptions()
                # 创建边选择规则
                rule = self.work_part.ScRuleFactory.CreateRuleEdgeDumb([edge], opt)
                rules.append(rule)
                opt.Dispose()

            # 将规则应用到收集器
            collector.ReplaceRules(rules, False)
            collector.AddEvaluationFilter(NXOpen.ScEvaluationFiltertype.LaminarEdge)

            # 添加边集合并设置圆角半径
            builder.AddChainset(collector, str(radius))

            # 提交特征创建
            return builder.CommitFeature()
        finally:
            builder.Destroy()

    def find_edges_of_face_z(self, face, z_value, tol=1e-3):
        """查找面上指定Z坐标的边"""
        edges = []
        for edge in face.GetEdges():
            point1, point2 = edge.GetVertices()
            z1 = point1.Z
            z2 = point2.Z
            # 如果边的任一顶点在指定Z坐标附近
            if math.isclose(z1, z_value, abs_tol=tol) or math.isclose(z2, z_value, abs_tol=tol):
                edges.append(edge)
        return edges

    def find_body_edges_at_z(self, body, z_value, tol=1e-3):
        """查找实体上指定Z坐标的所有边"""
        edges = []
        for face in body.GetFaces():
            edges.extend(self.find_edges_of_face_z(face, z_value, tol))
        return edges
    
    def find_outer_edges_at_top(self, body, radius, height, center_x=0, center_y=0, tol=1e-3):
        """查找圆柱体顶部的外边缘（圆形边缘）"""
        edges = []
        top_z = height  # 圆柱体顶部Z坐标
        
        for face in body.GetFaces():
            # 检查这个面是否是圆柱体的侧面
            if hasattr(face, 'GeometryType'):
                if face.GeometryType == NXOpen.Face.GeometryTypes.Cylinder:
                    # 获取圆柱面
                    surface = face.GetSurface()
                    if surface.SurfaceType == NXOpen.Surface.SurfaceTypes.Cylinder:
                        cylinder = surface
                        axis_point = cylinder.AxisPoint
                        axis_dir = cylinder.AxisDirection
                        
                        # 检查是否是垂直圆柱体
                        if math.isclose(axis_dir.X, 0, abs_tol=tol) and math.isclose(axis_dir.Y, 0, abs_tol=tol):
                            # 检查面的顶部边缘
                            for edge in face.GetEdges():
                                # 获取边的顶点
                                vertices = edge.GetVertices()
                                if len(vertices) >= 2:
                                    v1 = vertices[0]
                                    v2 = vertices[1]
                                    
                                    # 检查顶点是否在顶部
                                    if (math.isclose(v1.Z, top_z, abs_tol=tol) and 
                                        math.isclose(v2.Z, top_z, abs_tol=tol)):
                                        # 检查顶点是否在圆周上（距离中心点等于半径）
                                        dist1 = math.sqrt((v1.X - center_x)**2 + (v1.Y - center_y)**2)
                                        dist2 = math.sqrt((v2.X - center_x)**2 + (v2.Y - center_y)**2)
                                        
                                        if (math.isclose(dist1, radius, abs_tol=tol) and 
                                            math.isclose(dist2, radius, abs_tol=tol)):
                                            edges.append(edge)
        
        # 如果没找到，尝试用Z坐标查找
        if not edges:
            print("使用Z坐标方法查找顶部边缘...")
            edges = self.find_body_edges_at_z(body, top_z, tol)
            
            # 过滤出外边缘（距离中心点接近半径的边）
            outer_edges = []
            for edge in edges:
                vertices = edge.GetVertices()
                if len(vertices) >= 2:
                    v1 = vertices[0]
                    dist = math.sqrt((v1.X - center_x)**2 + (v1.Y - center_y)**2)
                    if math.isclose(dist, radius, abs_tol=tol*2):  # 放宽容差
                        outer_edges.append(edge)
            
            return outer_edges
        
        return edges


class ScrewCreator:
    def __init__(self):
        self.theSession = NXOpen.Session.GetSession()
        self.workPart = self.theSession.Parts.Work
        self.base_x = 0.0  # 基础X坐标
        self.base_y = 0.0  # 基础Y坐标
        self.base_z = 0.0  # 基础Z坐标（新增）

    def set_base_point(self, x=0.0, y=0.0, z=0.0):
        """设置基础点坐标（含 Z）"""
        self.base_x = x
        self.base_y = y
        self.base_z = z

    def create_cylinder1(self, start_z=0.0, length=80.0, diameter=30.0):
        """创建螺杆圆柱体。start_z 为相对于 base_z 的起点（函数内部会加 base_z）。"""
        cyl1_builder = self.workPart.Features.CreateCylinderBuilder(None)
        cyl1_builder.Origin = NXOpen.Point3d(self.base_x, self.base_y, self.base_z + start_z)
        cyl1_builder.Diameter.RightHandSide = str(diameter)
        cyl1_builder.Height.RightHandSide = str(length)
        cyl1_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)

        feat = cyl1_builder.CommitFeature()
        body = feat.GetBodies()[0]
        cyl1_builder.Destroy()
        return body

    def create_thread(self, start_z=0.0, diameter=30.0, thread_length=60.0):
        """创建攻牙（螺纹部分）。start_z 为相对于 base_z 的起点（函数内部会加 base_z）。"""
        thread_builder = self.workPart.Features.CreateCylinderBuilder(None)
        # 原代码是 start_z - thread_length 来定位圆柱起点，这里保留相对计算，再加 base_z
        thread_builder.Origin = NXOpen.Point3d(self.base_x, self.base_y, self.base_z + (start_z - thread_length))
        thread_builder.Diameter.RightHandSide = str(diameter)
        thread_builder.Height.RightHandSide = str(thread_length)
        thread_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)

        feat = thread_builder.CommitFeature()
        body = feat.GetBodies()[0]
        thread_builder.Destroy()
        return body

    def create_hex_prism(self, start_z=0.0, across_flats_distance=50.0, height=60.0):
        """创建六棱柱用于挖空。start_z 为相对于 base_z 的高度（函数内部会加 base_z）。"""
        circumradius = across_flats_distance / math.sqrt(3)

        # 创建六边形轮廓
        pts = []
        for i in range(6):
            ang = math.radians(60.0 * i)
            pts.append(NXOpen.Point3d(
                float(self.base_x + circumradius * math.cos(ang)),
                float(self.base_y + circumradius * math.sin(ang)),
                self.base_z + start_z))

        lines = []
        for i in range(6):
            p1 = pts[i]
            p2 = pts[(i + 1) % 6]
            lines.append(self.workPart.Curves.CreateLine(p1, p2))

        extrudeBuilder = self.workPart.Features.CreateExtrudeBuilder(NXOpen.Features.Feature.Null)
        section = self.workPart.Sections.CreateSection(0.001, 0.001, 0.05)
        extrudeBuilder.Section = section

        for ln in lines:
            ruleOpt = self.workPart.ScRuleFactory.CreateRuleOptions()
            rule = self.workPart.ScRuleFactory.CreateRuleBaseCurveDumb([ln], ruleOpt)
            section.AddToSection([rule], None, None, None,
                                 NXOpen.Point3d(0.0, 0.0, 0.0),
                                 NXOpen.Section.Mode.Create, False)
            ruleOpt.Dispose()

        extrudeBuilder.Direction = self.workPart.Directions.CreateDirection(
            NXOpen.Point3d(0.0, 0.0, 0.0),
            NXOpen.Vector3d(0.0, 0.0, -1.0),
            NXOpen.SmartObject.UpdateOption.WithinModeling
        )
        extrudeBuilder.Limits.StartExtend.Value.SetFormula("0")
        extrudeBuilder.Limits.EndExtend.Value.SetFormula(str(height))

        feat = extrudeBuilder.CommitFeature()
        body = feat.GetBodies()[0]
        extrudeBuilder.Destroy()

        for ln in lines:
            ln.Blank()

        return body

    def create_cylinder(self, start_z=0.0, radius=27.0, height=36.0):
        """创建螺母圆柱体。start_z 为相对于 base_z 的高度（函数内部会加 base_z）。"""
        cyl_builder = self.workPart.Features.CreateCylinderBuilder(None)
        cyl_builder.Origin = NXOpen.Point3d(self.base_x, self.base_y, self.base_z + start_z)
        cyl_builder.Diameter.RightHandSide = str(radius * 2)
        cyl_builder.Height.RightHandSide = str(height)
        cyl_builder.Direction = NXOpen.Vector3d(0.0, 0.0, 1.0)
        feat = cyl_builder.CommitFeature()
        body = feat.GetBodies()[0]
        cyl_builder.Destroy()
        return body

    def create_screw_model(self, screw_type, L, base_x=0.0, base_y=0.0, base_z=0.0):
        """创建完整的螺丝钉结构，基准点为螺母起始点（现在支持传入 Z）"""
        try:
            # 设置基础点坐标（含 Z）
            self.set_base_point(base_x, base_y, base_z)

            # 获取对应规格的参数
            specs = SCREW_SPECS[screw_type]
            H = specs["H"]  # 螺母直径
            T = specs["T"]  # 螺母高度
            SW = specs["SW"]  # 六角头对边距离
            B = specs["B"]  # 攻牙长度
            M = specs["M"]  # 螺杆直径

            # 计算螺杆长度 = 总长度 - 攻牙长度
            screw_length = L - B

            # 基准点设为螺母起始点（原点），但现在是 self.base_z
            base_z_val = self.base_z

            # 计算各部件的位置（基于螺母起始点 base_z_val）
            nut_start_z = 0.0  # 相对于 base_z 的位置（0 表示螺母从 base_z 开始）
            nut_end_z = nut_start_z + T  # 螺母结束点（相对值）

            # 螺杆在螺母下方（负Z方向）
            screw_start_z = nut_start_z - screw_length
            screw_end_z = nut_start_z

            # 攻牙在螺杆下方（负Z方向）
            thread_start_z = screw_start_z  # 攻牙起始点与螺杆起始点相同（相对值）
            thread_end_z = thread_start_z - B

            # 六棱柱的位置与螺母相同（用于减去）
            hex_start_z = nut_end_z

            print(f"开始创建螺丝钉 {screw_type} (基准点：螺母起始点):")
            print(f"  总长度 L: {L}mm")
            print(f"  基准点坐标: ({base_x}, {base_y}, {base_z})")
            print(f"  螺母起始点（绝对 Z）: {base_z_val:.1f}mm")
            print(f"  螺母高度 T: {T}mm")
            print(f"  螺母直径 H: {H}mm")
            print(
                f"  螺杆长度: {screw_length}mm (从 相对Z={screw_start_z:.1f} 到 相对Z={screw_end_z:.1f}; 绝对Z 从 {self.base_z + screw_start_z:.1f} 到 {self.base_z + screw_end_z:.1f})")
            print(f"  螺杆直径 M: {M}mm")
            print(f"  攻牙长度 B: {B}mm (相对Z 从 {thread_start_z:.1f} 到 {thread_end_z:.1f})")
            print(f"  六角头对边 SW: {SW}mm")

            # ============ 关键修改：先创建螺母圆柱体并倒角 ============
            print("创建螺母圆柱体...")
            nut_body = self.create_cylinder(
                start_z=nut_start_z,
                radius=H / 2,
                height=T
            )
            
            # 在挖孔之前先对螺母顶部外边缘进行倒角
            print("对螺母圆柱体顶部外边缘进行倒角（挖孔前）...")
            blend_tool = EdgeBlendTool(self.workPart)
            
            # 计算螺母顶部的绝对Z坐标
            nut_top_z_abs = self.base_z + (nut_start_z + T)
            
            # 查找螺母顶部的外边缘（圆形边缘）
            nut_radius = H / 2
            nut_top_edges = blend_tool.find_outer_edges_at_top(
                nut_body, 
                nut_radius, 
                T,  # 圆柱体高度
                self.base_x, 
                self.base_y,
                tol=0.01
            )
            
            print(f"找到 {len(nut_top_edges)} 条螺母顶部外边缘")
            
            # 对螺母顶部外边缘进行倒角（半径根据螺母规格调整）
            nut_blend_radius = min(1.0, H / 20)  # 倒角半径取螺母直径的1/20，最大1mm
            if nut_top_edges:
                blend_tool.blend_edges(nut_top_edges, nut_blend_radius)
                print(f"螺母顶部外边缘倒角完成，半径: {nut_blend_radius}mm")
            else:
                print("警告：未找到螺母顶部外边缘，尝试备用方法...")
                # 备用方法：查找所有顶部边缘，然后过滤
                all_top_edges = blend_tool.find_body_edges_at_z(nut_body, nut_top_z_abs, tol=0.01)
                if all_top_edges:
                    # 只对距离中心点接近半径的边缘进行倒角
                    filtered_edges = []
                    for edge in all_top_edges:
                        vertices = edge.GetVertices()
                        if len(vertices) > 0:
                            v1 = vertices[0]
                            dist = math.sqrt((v1.X - self.base_x)**2 + (v1.Y - self.base_y)**2)
                            if math.isclose(dist, nut_radius, abs_tol=0.1):
                                filtered_edges.append(edge)
                    
                    if filtered_edges:
                        blend_tool.blend_edges(filtered_edges, nut_blend_radius)
                        print(f"螺母顶部外边缘倒角完成（备用方法），半径: {nut_blend_radius}mm")
            
            # ============ 现在创建六棱柱并进行挖孔 ============
            print("创建六棱柱...")
            hex_body = self.create_hex_prism(
                start_z=hex_start_z,
                across_flats_distance=SW,
                height=T
            )

            # 布尔运算 - 从螺母中减去六棱柱
            print("执行螺母布尔运算（挖孔）...")
            bool_builder = self.workPart.Features.CreateBooleanBuilder(NXOpen.Features.BooleanFeature.Null)
            bool_builder.Target = nut_body
            bool_builder.Tool = hex_body
            bool_builder.Operation = NXOpen.Features.BooleanFeature.BooleanType.Subtract
            result_feat = bool_builder.CommitFeature()
            bool_builder.Destroy()

            # 3) 创建螺杆
            print("创建螺杆...")
            screw_body = self.create_cylinder1(
                start_z=screw_start_z,
                length=screw_length,
                diameter=M
            )

            # 4) 创建攻牙（在螺杆下方）
            print("创建攻牙...")
            thread_body = self.create_thread(
                start_z=thread_start_z,
                diameter=M,
                thread_length=B
            )

            # ============ 对攻牙顶部边缘倒角 ============
            print("对攻牙顶部边缘进行倒角...")
            # 计算绝对Z坐标：相对坐标 + 基础Z
            thread_top_z_abs = self.base_z + (thread_start_z - B)
            print(f"攻牙顶部边缘绝对Z坐标: {thread_top_z_abs:.3f}mm")

            # 查找攻牙顶部边缘
            thread_top_edges = blend_tool.find_body_edges_at_z(thread_body, thread_top_z_abs, tol=0.01)
            print(f"找到 {len(thread_top_edges)} 条攻牙顶部边缘")

            # 对攻牙顶部边缘进行倒角（半径根据螺丝规格调整）
            thread_radius = min(1.0, M / 10)  # 倒角半径取螺杆直径的1/10，最大1mm
            if thread_top_edges:
                blend_tool.blend_edges(thread_top_edges, thread_radius)
                print(f"攻牙顶部倒角完成，半径: {thread_radius}mm")
            else:
                print("警告：未找到攻牙顶部边缘")

            print(f"螺丝钉 {screw_type} 创建完成！总长度: {L:.1f}mm")
            print(f"基准点：螺母起始点 (X={base_x}, Y={base_y}, Z={base_z})")
            print("倒角处理完成：")
            print(f"  螺母顶部外边缘倒角：半径 {nut_blend_radius}mm（挖孔前完成）")
            print(f"  攻牙顶部倒角：半径 {thread_radius}mm")
            print("注意：内六角孔边缘保持锐利，没有倒角")

            return True

        except Exception as e:
            print(f"错误: {str(e)}")
            import traceback
            print(traceback.format_exc())
            return False

        finally:
            try:
                self.workPart.ModelingViews.WorkView.Fit()
            except:
                pass


# ------------------------------------------------------------------------------
# Represents Block Styler application cls
# ------------------------------------------------------------------------------
class dddd:
    # static class members
    theSession = None
    theUI = None

    def __init__(self):
        try:
            self.theSession = NXOpen.Session.GetSession()
            self.theUI = NXOpen.UI.GetUI()
            self.theDlxFileName = r"C:\Users\cxhcx\Desktop\DLX\luo si ding.dlx"
            self.theDialog = self.theUI.CreateDialog(self.theDlxFileName)
            self.theDialog.AddApplyHandler(self.apply_cb)
            self.theDialog.AddOkHandler(self.ok_cb)
            self.theDialog.AddUpdateHandler(self.update_cb)
            self.theDialog.AddInitializeHandler(self.initialize_cb)
            self.theDialog.AddDialogShownHandler(self.dialogShown_cb)

            # 创建螺丝创建器实例
            self.screw_creator = ScrewCreator()

        except Exception as ex:
            # ---- Enter your exception handling code here -----
            raise ex

    def Launch(self):
        dialogResponse = NXOpen.BlockStyler.BlockDialog.DialogResponse.Invalid
        try:
            dialogResponse = self.theDialog.Launch()
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

        return dialogResponse

    # ------------------------------------------------------------------------------
    # Method Name: Dispose
    # ------------------------------------------------------------------------------
    def Dispose(self):
        if self.theDialog != None:
            self.theDialog.Dispose()
            self.theDialog = None

    # ------------------------------------------------------------------------------
    # ---------------------Block UI Styler Callback Functions--------------------------
    # ------------------------------------------------------------------------------

    # ------------------------------------------------------------------------------
    # Callback Name: initialize_cb
    # ------------------------------------------------------------------------------
    def initialize_cb(self):
        try:
            # 只查找原有的UI控件，不添加XY坐标控件
            self.enum0 = self.theDialog.TopBlock.FindBlock("enum0")
            self.double0 = self.theDialog.TopBlock.FindBlock("double0")
            self.double01 = self.theDialog.TopBlock.FindBlock("double01")
            self.double02 = self.theDialog.TopBlock.FindBlock("double02")
            self.double03 = self.theDialog.TopBlock.FindBlock("double03")
            self.double04 = self.theDialog.TopBlock.FindBlock("double04")
            self.double05 = self.theDialog.TopBlock.FindBlock("double05")

            # 设置初始值 - 默认选择M3
            self.update_screw_parameters("M3")

        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

    def update_screw_parameters(self, screw_type):
        """根据选择的螺丝型号更新参数"""
        try:
            specs = SCREW_SPECS[screw_type]

            # 所有 Value 必须是 float，而不是 int
            self.double0.Value = float(specs["SW"])  # 内六角对边长度
            self.double01.Value = float(specs["H"])  # 螺母直径
            self.double02.Value = float(specs["T"])  # 螺母高度
            self.double03.Value = float(specs["B"])  # 攻牙长度
            self.double04.Value = float(specs["M"])  # 螺杆直径

            # 默认总长度 L（可编辑）
            if self.double05.Value == 0:
                self.double05.Value = float(specs["B"] + 50)

        except Exception as ex:
            self.theUI.NXMessageBox.Show(
                "Block Styler",
                NXOpen.NXMessageBox.DialogType.Error,
                f"更新参数错误: {str(ex)}"
            )

    def dialogShown_cb(self):
        try:
            # ---- Enter your callback code here -----
            pass
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

    def apply_cb(self):
        errorCode = 0
        try:
            # 获取当前选择的螺丝型号
            enum_props = self.enum0.GetProperties()
            selected_index = enum_props.GetEnum("Value")
            screw_types = list(SCREW_SPECS.keys())
            screw_type = screw_types[selected_index]

            # 获取总长度L
            L = self.double05.Value

            # 使用固定的XY坐标 (0, 0) - 参数化但默认值为0
            base_x = 0.0
            base_y = 0.0
            base_z = 0.0  # 这里默认 Z 为 0，如果需要 UI 输入 Z，可以在 dlx 中增加一个控件并读取它的 Value

            # 创建螺丝模型（传入基础坐标，含 Z）
            success = self.screw_creator.create_screw_model(screw_type, L, base_x, base_y, base_z)

            if success:
                self.theUI.NXMessageBox.Show("成功", NXOpen.NXMessageBox.DialogType.Information,
                                             f"螺丝 {screw_type} 创建成功！\n螺母顶部外边缘已倒角\n内六角孔边缘保持锐利")
            else:
                self.theUI.NXMessageBox.Show("错误", NXOpen.NXMessageBox.DialogType.Error, "螺丝创建失败！")

        except Exception as ex:
            # ---- Enter your exception handling code here -----
            errorCode = 1
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

        return errorCode

    # ------------------------------------------------------------------------------
    # Callback Name: update_cb
    # ------------------------------------------------------------------------------
    def update_cb(self, block):
        try:
            if block == self.enum0:
                # 当选择型号改变时，更新其他参数
                enum_props = self.enum0.GetProperties()
                selected_index = enum_props.GetEnum("Value")
                screw_types = list(SCREW_SPECS.keys())
                screw_type = screw_types[selected_index]
                self.update_screw_parameters(screw_type)

        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

        return 0

    # ------------------------------------------------------------------------------
    # Callback Name: ok_cb
    # ------------------------------------------------------------------------------
    def ok_cb(self):
        errorCode = 0
        try:
            # ---- Enter your callback code here -----
            errorCode = self.apply_cb()
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            errorCode = 1
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

        return errorCode

    def GetBlockProperties(self, blockID):
        try:
            return self.theDialog.GetBlockProperties(blockID)
        except Exception as ex:
            # ---- Enter your exception handling code here -----
            self.theUI.NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))

        return None


def main():
    thedddd = None
    try:
        thedddd = dddd()
        #  The following method shows the dialog immediately
        thedddd.Launch()
    except Exception as ex:
        # ---- Enter your exception handling code here -----
        NXOpen.UI.GetUI().NXMessageBox.Show("Block Styler", NXOpen.NXMessageBox.DialogType.Error, str(ex))
    finally:
        if thedddd != None:
            thedddd.Dispose()
            thedddd = None


if __name__ == '__main__':
    main()