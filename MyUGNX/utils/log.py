import NXOpen 
def nx_log(msg: str, level: str = "info") -> None:
    """NX 专用日志输出（主实现）"""
    session=NXOpen.Session.GetSession()
    lw=session.ListingWindow
    lw.Open()
    lw.WriteLine(f"[NX-{level.upper()}] {msg}")

# 新风格快捷函数
def info(msg: str): nx_log(msg, "info")
def warn(msg: str): nx_log(msg, "warn")
def error(msg: str): nx_log(msg, "error")

# 旧风格兼容接口（可选：加警告提示未来废弃）
# def info(msg: str):
#     """
#     ⚠️ 已弃用：请改用 info(), warn(), error()
#     兼容旧代码，仅输出 INFO 级别日志。
#     """
#     nx_log(msg, "info")