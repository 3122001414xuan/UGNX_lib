import NXOpen
from ..utils.log import info
def delete_objects(objects: list):
    """
    安全删除 NX 对象（支持 Feature, Body 等 TaggedObject）
    
    参数:
        objects (list): 要删除的对象列表（如 [feature1, body2, ...]）
    """
    if not objects:
        return

    session = NXOpen.Session.GetSession()
    work_part = session.Parts.Work

    # 1. 设置 Undo 标记（可选，用于支持撤销）
    mark_id = session.SetUndoMark(NXOpen.Session.MarkVisibility.Invisible, "DeleteObjects")
    
    try:
        # 2. 清空错误列表
        session.UpdateManager.ClearErrorList()
        
        # 3. 将对象加入删除列表
        n_errs = session.UpdateManager.AddObjectsToDeleteList(objects)
        
        # 4. 执行删除更新
        newest_mark = session.NewestVisibleUndoMark
        session.UpdateManager.DoUpdate(newest_mark)
        
    except Exception as e:
        info(f"删除失败: {e}")
    finally:
        # 5. 清理 Undo 标记（可选）
        session.DeleteUndoMark(mark_id, None)