本文档用于指导使用MyUGNX模块,使用户可以快速上手使用MyUGNX模块。

一、模块介绍
    懒得写了，留待后续完善


二、模块使用方法
    1.导入模块
        (1)与MyUGNX模块同目录下创建一个.py文件，并导入MyUGNX模块：
            import MyUGNX
            或者from MyUGNX import *
        懒得写文档了
    2.使用模块
        (1)简单特征的创建：
            使用primitives下的函数创建特征
                支持的一级特征有：圆柱，圆锥，圆台，球体，多棱柱，多棱台，长方体
                支持的二级特征有：空心圆柱，螺旋柱
            使用布尔运算创建二级特征
        (2)自定义特征的创建：
            创建的流程：点->线->截面->特征
            点：使用MyPolygon类添加点
            线：使用MyPolygon类的create函数创建直线或者使用MyCurve类创建曲线
            面：使用SectionCreator类将线创建为面
            特征：使用MyBuilder类按截面创建为特征
            示例：
            my_polygon1 = MyPolygon()
            my_polygon2 = MyPolygon()
            my_polygon1.add_point(point)#添加一个局部坐标点
            ....
            my_polygon1.create()         #创建线
            my_polygon2.add_point(point)
            ....
            my_polygon2.create()
            section1 = SectionCreator().create_section_from_MyPolygon(my_polygon1)  #创建截面示例
            section2 = SectionCreator().create_section_from_MyPolygon(my_polygon2)
            feature=MyBuilder().loft_Sections([section1,section2])                  #将两个截面放样
    懒得写了，留待后续完善
三、自定义类型说明
    1.CoordInput 类型
        用于获取用户关于点的输入，解决函数定义时无法支持多类型的点输入，支持的输入类型有：
            Vec3
            Tuple[float, float, float] 
            List[float]
            NXOpen.Point3d
        注意该类型只用于函数的参数，不能用于返回值
        函数如果使用CoordInput类型作为参数，在函数中应立刻转化为Vec3类型
        示例：
            def my_function(point: CoordInput=(0.0, 0.0, 0.0)):
                point = VectorUtils.to_vec3(point)
                ...
            my_function((1.0,, 2.0, 3.0))
            my_function(NXOpen.Point3d(1.0, 2.0, 3.0))
    2.FaceInput类型
        用于获取用户关于面的输入，解决函数定义时无法支持多类型的面输入，支持的输入类型有：
            NXOpen.Face和List[NXOpen.Face]
            NXOpen.Body和List[NXOpen.Body]
            NXOpen.Feature和List[NXOpen.Feature]
        注意该类型只用于函数的参数，不能用于返回值
        函数如果使用FaceInput类型作为参数，在函数中应立刻转化为List[NXOpen.Face]类型
        示例：
            def my_function(faces: FaceInput=[]):
                faces=GeomConverter.to_faces(faces)
                ...
            my_function([NXOpen.Face, NXOpen.Face])
            my_function(NXOpen.Body)
            my_function(NXOpen.Feature)
    3.BodyInput类型
        用于获取用户关于面的输入，解决函数定义时无法支持多类型的面输入，支持的输入类型有：
            NXOpen.Body和List[NXOpen.Body]
            NXOpen.Feature和List[NXOpen.Feature]
        注意该类型只用于函数的参数，不能用于返回值
        函数如果使用BodyInput类型作为参数，在函数中应立刻转化为List[NXOpen.Body]类型
        示例：
            def my_function(bodies: BodyInput=[]):
                bodies=GeomConverter.to_bodies(bodies)
                ...
            my_function([NXOpen.Body, NXOpen.Body])
            my_function(NXOpen.Feature)
    4.Vec3类型
        该类型为自定义向量，用于解决NXOpen中需要向量运算的部分
        创建方法：
            Vec3(x, y, z)
        该类型为本系统的标准向量类型，所有向量运算均使用该类型
        与NXOpen应转化为对于类型
        示例：
            def my_function(point: Vec3,direction: Vec3):
                point = VectorUtils.from_vec3_to_nx_point(point)
                direction = VectorUtils.from_vec3_to_nx_vector(direction)
                ...
    5.LCS类型
        该类型用于创建局部坐标系，用于支持特征在任意坐标系下创建
        当前所有支持LCS的函数的参数的点均为默认基于局部坐标系的，而LCS的默认坐标系为全局坐标系
        创建方法：
            LCS(origin=Vec3(), x_axis=Vec3(1.0, 0.0, 0.0), y_axis=Vec3(0.0, 1.0, 0.0), z_axis=Vec3(0.0, 0.0, 1.0))
        注意如果在相对坐标系下创建基于该相对坐标系的相对坐标系，应当转化为基于全局坐标系的相对坐标系
        示例：
            def my_function(lcs: LCS):
            new_lcs=lcs.local_to_new_local(new_lcs) #new_lcs为你希望的基于局部坐标系的相对坐标系
    6.MyCurve类型
        自定义绘制类型，用于与NXOpen进行交互
        支持局部坐标系下的绘制
        注意为简化绘制流程，该类型曲线绘制部分的绘制平面均为xOy平面，即圆，椭圆，圆弧均垂直于相对坐标系的z轴
        示例：
        my_curve = MyCurve(lcs=LCS(origin=Vec3(), x_axis=Vec3(1.0, 0.0, 0.0), y_axis=Vec3(0.0, 0.0, 1.0), z_axis=Vec3(0.0, 1.0, 0.0)))#这里将全局坐标系的y轴作为相对坐标系的z轴
        my_curve.create_circle(center=Vec3(0.0, 0.0, 0.0), radius=1.0)
        实际绘制效果为垂直于全局坐标系的y轴的圆
    7.MyPolygon类型
        自定义多边形类型，用于与NXOpen进行交互
        支持局部坐标系下的绘制
        示例：
        my_polygon = MyPolygon(lcs=LCS(origin=Vec3(), x_axis=Vec3(1.0, 0.0, 0.0), y_axis=Vec3(0.0, 0.0, 1.0), z_axis=Vec3(0.0, 1.0, 0.0)))#这里将全局坐标系的y轴作为相对坐标系的z轴
        my_polygon.add_point(Vec3(0.0, 0.0, 0.0))
        my_polygon.add_point(Vec3(1.0, 0.0, 0.0))
        my_polygon.add_point(Vec3(1.0, 1.0, 0.0))
        my_polygon.add_point(Vec3(0.0, 1.0, 0.0))
        my_polygon.create()
        实际绘制效果为垂直于全局坐标系的y轴的正方形
    懒得写了，留待后续完善
四、补充说明
    1.该系统的提供的所有一级组件和二级组件的center参数均为几何体的底面中心
    2.如果想创建任意方向的任意点的几何体，请使用LCS类和center参数调整
    懒得写了，留待后续完善

懒得写了，留待后续完善


                
            

