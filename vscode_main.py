from MyUGNX import *
import math


if __name__ == "__main__":
    v1 = Vec3(1.0, 2.0, 3.0)
    # 从 tuple
    v2 = Vec3((1.0, 2.0, 3.0))

    # 从 list
    v3 = Vec3([1.0, 2.0, 3.0])

    # 从另一个 Vec3
    v4 = Vec3(v1)

    # 从 dict（可选）
    v5 = Vec3({'x': 1.0, 'y': 2.0, 'z': 3.0})

    print(v1)
    print(v2)
    print(v3)
    print(v4)
    print(v5)