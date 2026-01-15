from .log import  info
import  NXOpen


#移除特征，只保留几何体
def remove_all_parameters():
    theSession = NXOpen.Session.GetSession()
    workPart = theSession.Parts.Work
    bodies = workPart.Bodies
    
    if not bodies:
        info("No solid bodies found.")
        return

    # 2. 创建 RemoveParameters builder
    removeParamsBuilder = workPart.Features.CreateRemoveParametersBuilder()
    
    try:
        # 3. 遍历 bodies 列表，逐个添加到 ObjectsToProcess
        for body in bodies:
            removeParamsBuilder.Objects.Add(body)
        removeParamsBuilder.Commit()
    finally:
        #销毁构建器
        removeParamsBuilder.Destroy()     

