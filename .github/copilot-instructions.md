**Purpose**
- **目标**: 帮助 AI 编码代理快速上手本仓库，聚焦于仓库结构、关键模块、导入/路径约定及常见开发流程。

**Big Picture（总体架构）**
- **核心库**: MyUGNX 目录实现了几何与构造器模块（见 [MyUGNX](MyUGNX/)），主要子包包括 builders、geometry、operations、primitives、utils。
- **组件/零件目录**: 项目以“零件库”、“组件库”、“模胚库”等目录组织具体零件脚本（见 [零件库](零件库/)、[组件库](组件库/)、[模胚库](模胚库/)）。这些脚本通常是可直接运行或导入的单文件构件。
- **数据流/职责分离**: 
  - geometry/* 提供曲线、截面与草图的数据结构。
  - primitives/* 提供基础几何生成函数（圆柱、圆环等）。
  - builders/* 负责高层次构造（组合 primitives + transforms）。
  - operations/* 负责布尔运算、颜色与边处理等对已建几何的变换。

**关键文件与示例**
- 入口/快速验证: [test.py](test.py)（仓库根）可用于快速 smoke-run。
- 路径/导入约定: [path_helper.py](path_helper.py)（仓库根）用于调整 sys.path 或协助在非安装状态下导入本地包。
- 重要实现样例: [MyUGNX/builders/常用构造器.py](MyUGNX/builders/常用构造器.py)、[MyUGNX/geometry/sketch.py](MyUGNX/geometry/sketch.py)、[MyUGNX/primitives/basic.py](MyUGNX/primitives/basic.py)、[MyUGNX/operations/boolean.py](MyUGNX/operations/boolean.py)
- 零件示例: [模胚库/2730.py](模胚库/2730.py) 展示单个零件脚本的典型结构（参数、构造流程、输出/显示）。

**项目风格与约定（可被 AI 利用）**
- 文件名与模块名：仓库包含大量中文文件名与带空格的文件（例如 组件库/垃圾钉 (2).py），这会影响直接通过模块名导入。优先使用 package 形式或通过 path_helper 动态导入。
- 包结构：许多目录含有 __init__.py，意味着可以使用包导入（例如 from MyUGNX.geometry import curve）。
- 相对/绝对导入：库内部倾向于包式导入（MyUGNX.*）；脚本示例通常通过修改 sys.path（或 path_helper）在根目录直接运行。

**运行与调试**
- 快速运行示例脚本：在仓库根运行 python test.py。
- 交互/调试：可以在脚本顶部插入简单的 main 流程或使用 IDE 的“运行文件”功能；若导入失败，先执行 path_helper.py 来修正路径。

**外部依赖与集成点**
- 仓库中未发现显式 requirements.txt 或常见第三方依赖声明（如 numpy/pytest）。如果运行出现 ImportError，请检查脚本内 import 语句并安装所需包。
- 特殊文件：组件库中存在非 Python 文件（例如 luo si ding.dlx），注意这些是外部资源/二进制/数据文件，不应当当作 Python 模块导入。

**对 AI 的具体操作建议（短、可操作）**
- 首次导入/运行脚本：在建议的执行段先运行 path_helper.py，然后再执行目标脚本（例如 test.py 或 模胚库/2730.py）。
- 修改或新增零件脚本时：保持与现有脚本相同的参数化风格与顶层可运行示例（参见 模胚库/2730.py）。
- 遇到中文或带空格的文件名：优先通过 importlib.machinery.SourceFileLoader 或将父目录加入 sys.path 来动态加载，而不是直接用 import xxx。

**可引用的位置（检查点）**
- 包入口: [MyUGNX](MyUGNX/)
- 构造器样例: [MyUGNX/builders/常用构造器.py](MyUGNX/builders/常用构造器.py)
- 草图/曲线: [MyUGNX/geometry/sketch.py](MyUGNX/geometry/sketch.py)
- 示例脚本: [test.py](test.py)、[模胚库/2730.py](模胚库/2730.py)

请审阅上述要点：是否需要我把 path_helper 的具体用法（示例代码片段）加入到文档中，或将某些目录的示例补充为“快速运行”命令？