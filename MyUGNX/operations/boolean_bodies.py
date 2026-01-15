import NXOpen
import NXOpen.Features
from ..utils import *
# ==================== 统一的 Collector 模式布尔操作核心逻辑 ====================
def _create_collector_boolean(
    target_input: BodyInput,
    tool_input: BodyInput,
    operation_type: NXOpen.Features.Feature.BooleanType,
    retain_tools: bool,
    retain_targets: bool,
    tolerance: float = 0.001
) -> Union[NXOpen.Features.BooleanFeature, None]:
    """
    内部辅助函数：执行所有基于 Collector 模式的布尔操作。
    """
    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    all_target_bodies = GeomConverter.to_bodies(target_input)
    all_tool_bodies = GeomConverter.to_bodies(tool_input)

    if not all_target_bodies and operation_type != NXOpen.Features.Feature.BooleanType.Unite:
        # 减法或交集没有目标体无法执行
        raise ValueError("Target input has no bodies.")
    if not all_tool_bodies and operation_type != NXOpen.Features.Feature.BooleanType.Unite:
        # 减法或交集没有工具体无法执行
        return None
    
    # Union 特殊处理：如果目标体和工具体都没有，则无法执行
    if operation_type == NXOpen.Features.Feature.BooleanType.Unite and not (all_target_bodies or all_tool_bodies):
        raise ValueError("Union input has no bodies.")

    boolean_builder = None
    target_collector = None
    tool_collector = None
    target_rule = None
    tool_rule = None
    
    try:
        # 2. 创建布尔构建器 (Collector 模式)
        boolean_builder = work_part.Features.CreateBooleanBuilderUsingCollector(
            NXOpen.Features.BooleanFeature.Null
        )

        # 3. 目标体收集器设置
        if all_target_bodies:
            target_collector = work_part.ScCollectors.CreateCollector()
            target_options = work_part.ScRuleFactory.CreateRuleOptions()
            target_options.SetSelectedFromInactive(False)
            target_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
                all_target_bodies, True, target_options
            )
            target_options.Dispose()
            target_collector.ReplaceRules([target_rule], False)
            boolean_builder.TargetBodyCollector = target_collector

        # 4. 工具体收集器设置
        if all_tool_bodies:
            tool_collector = work_part.ScCollectors.CreateCollector()
            tool_options = work_part.ScRuleFactory.CreateRuleOptions()
            tool_options.SetSelectedFromInactive(False)
            tool_rule = work_part.ScRuleFactory.CreateRuleBodyDumb(
                all_tool_bodies, True, tool_options
            )
            tool_options.Dispose()
            tool_collector.ReplaceRules([tool_rule], False)
            boolean_builder.ToolBodyCollector = tool_collector

        # 5. 设置布尔操作参数
        boolean_builder.Tolerance = tolerance
        boolean_builder.Operation = operation_type
        
        # 6. 设置保留选项
        boolean_builder.CopyTools = retain_tools
        boolean_builder.CopyTargets = retain_targets

        # 7. 提交操作
        result_feature = boolean_builder.CommitFeature()

        return result_feature

    except Exception as e:
        # 捕获并处理所有可能的错误 (如不相交或几何失败)
        info(f"布尔操作失败 ({operation_type}). 错误: {e}")
        return None
        
    finally:
        # 确保销毁所有资源
        if boolean_builder is not None:
            boolean_builder.Destroy()

        if target_rule: target_rule.Dispose()
        if tool_rule: tool_rule.Dispose()


# ==================== 改造后的三个标准函数 ====================

def boolean_subtract(
    target_feature: BodyInput, 
    tool_feature: BodyInput, 
    retain_tools: bool = False, 
    retain_targets: bool = False
) -> Union[NXOpen.Features.BooleanFeature, None]:
    """
    【Collector模式】对多个目标体执行布尔减法 (Subtract)。
    
    参数:
        target_feature (FeatureBodyInput): 目标特征，将从该特征中减去工具特征
        tool_feature (FeatureBodyInput): 工具特征，将从目标特征中减去的特征
        retain_tools (bool, optional): 是否保留工具特征，默认为True
        retain_targets (bool, optional): 是否保留目标特征，默认为False
    
    返回值:
        Union[NXOpen.Features.BooleanFeature, None]: 布尔减法操作创建的特征对象，如果操作失败则返回None
    """
    return _create_collector_boolean(
        target_feature,
        tool_feature,
        NXOpen.Features.Feature.BooleanType.Subtract,
        retain_tools=retain_tools,
        retain_targets=retain_targets
    )

def boolean_union(
    target_feature:BodyInput, 
    tool_feature: BodyInput,
    retain_tools: bool = False, 
    retain_targets: bool = False
) -> Union[NXOpen.Features.BooleanFeature, None]:
    """
    【Collector模式】对多个目标体和工具体执行布尔加法 (Unite)，
    严格遵循：第一个体为目标体，其余为工具体。
    """
    # 集合所有需要合并的体
    all_bodies = GeomConverter.to_bodies(target_feature) + GeomConverter.to_bodies(tool_feature)

    if len(all_bodies) <= 1:
        return None # 没有 Union 的必要
    
    # 1. 严格分离：第一个体作为目标体，其余为工具体
    target_body = all_bodies[0] 
    tool_bodies = all_bodies[1:]

    return _create_collector_boolean(
        # Target Input 必须是包含单个 Body 的列表
        target_input=[target_body],
        tool_input=tool_bodies,  
        operation_type=NXOpen.Features.Feature.BooleanType.Unite,
        retain_tools=retain_tools, 
        retain_targets=retain_targets
    )


def boolean_intersection(
    target_feature: BodyInput, 
    tool_feature: BodyInput,
    retain_tools: bool = False, 
    retain_targets: bool = False
) -> Union[NXOpen.Features.BooleanFeature, None]:
    """
    【Collector模式】对多个目标体执行布尔交集 (Intersect)。
    """
    return _create_collector_boolean(
        target_feature,
        tool_feature,
        NXOpen.Features.Feature.BooleanType.Intersect,
        retain_tools=retain_tools,
        retain_targets=retain_targets
    )


