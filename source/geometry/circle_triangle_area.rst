圆与三角形的相交面积计算
==========================

在有限体积法、嵌入边界方法或界面追踪方法中，除了规则网格单元外，
有时也需要计算圆形区域与一个三角形单元的相交面积。
二维情况下，这个问题可以转化为沿三角形边界累加有向面积贡献。


二维情况：圆与三角形的相交面积
------------------------------

设圆形区域为

.. math::

   (x-c_x)^2+(y-c_y)^2 \le R^2

其中 :math:`(c_x,c_y)` 是圆心，:math:`R` 是半径。
三角形单元由三个顶点

.. math::

   P_1=(x_1,y_1),\quad P_2=(x_2,y_2),\quad P_3=(x_3,y_3)

给出。需要计算的相交面积为

.. math::

   A = |T\cap C|

其中 :math:`T` 表示三角形区域，:math:`C` 表示圆形区域。
圆形与三角形单元的几何关系如 :numref:`fig-circle-triangle-area` 所示。

.. _fig-circle-triangle-area:
.. figure:: fig/circle_triangle_area.png

    圆形与三角形单元的相交区域

为了简化公式，先将坐标系平移到圆心处。令

.. math::

   X=x-c_x,\quad Y=y-c_y

则圆形变为

.. math::

   X^2+Y^2 \le R^2

三角形顶点也相应平移为

.. math::

   \tilde P_i=(x_i-c_x,y_i-c_y),\quad i=1,2,3

下面的公式都在平移后的坐标系中书写。


有向面积分解
------------

将三角形顶点按有向顺序排列:
- 如果顶点按逆时针顺序排列，最终面积为正；
- 如果顶点按顺时针顺序排列，最终面积为负。

实际需要无符号相交面积时，可以在最后取绝对值。

对三角形的每一条有向边 :math:`P_iP_{i+1}`，其中 :math:`P_4=P_1`，
计算由圆心 :math:`O`、端点 :math:`P_i`、:math:`P_{i+1}` 构成的圆心三角形
与圆的有向相交面积贡献。
于是有

.. math::

   A_{\text{signed}}
   =
   \sum_{i=1}^{3}
   \operatorname{SignedOriginTriArea}(P_i,P_{i+1},R)

最终相交面积为

.. math::

   A=|A_{\text{signed}}|


所以对于一个三角形,甚至是多边形,都可以将其分解为,以圆心为原点的三角形的分解之和,
如 :numref:`fig-circle-triangle-decomposition` 所示。
这个分解的好处是只需要处理一条有向线段与圆之间的关系。

.. _fig-circle-triangle-decomposition:
.. figure:: fig/circle_triangle_decomposition.png

    以圆心为原点的三角形有向面积分解


一个点在原点的三角形有向面积计算
--------------------------------

这里取 :numref:`fig-circle-triangle-decomposition` 中的三角形 :math:`\triangle O P_2 P_3` 为例子，这里记为 :math:`\triangle OAB` 。
其中 :math:`O` 是圆心，点 :math:`A` 和 :math:`B` 分别对应三角形或多边形分解中的两个相邻顶点，如 :numref:`fig-circle-triangle-component` 所示。

.. _fig-circle-triangle-component:
.. figure:: fig/circle_triangle_component.png

    圆心三角形与圆的有向相交面积

定义

.. math::

   \operatorname{SignedOriginTriArea}(A,B,R)

为有向边 :math:`AB` 对圆形相交面积的贡献。
设

.. math::

   A=(x_A,y_A),\quad B=(x_B,y_B)

点到圆心的距离为

.. math::

   d_A=\sqrt{x_A^2+y_A^2},\quad d_B=\sqrt{x_B^2+y_B^2}

有向三角形面积定义为

.. math::

   A_\triangle(A,B)
   =
   \frac{1}{2}
   (x_Ay_B-x_By_A)

有向扇形面积定义为

.. math::

   A_{\text{sector}}(A,B)
   =
   \frac{1}{2}R^2\Delta\theta

其中 :math:`\Delta\theta` 是从向量 :math:`OA` 到 :math:`OB` 的有向夹角。

根据点 :math:`A` 和 :math:`B` 与圆的关系，可以把计算分为以下几种情况：

- 两个端点都在圆内
- 两个端点都在圆外
- 一个端点在圆内，一个端点在圆外


两端点都在圆内
^^^^^^^^^^^^^^



.. _fig-circle-triangle-component-inside:
.. figure:: fig/circle_triangle_component_inside.png

    两个端点都在圆内时的圆心三角形

如果

.. math::

   d_A\le R,\quad d_B\le R

则整个圆心三角形 :math:`\triangle OAB` 都在圆内。几何关系如 :numref:`fig-circle-triangle-component-inside` 所示。
此时直接返回有向三角形面积：

.. math::

   \operatorname{SignedOriginTriArea}(A,B,R)
   =
   A_\triangle(A,B)


两端点都在圆外
^^^^^^^^^^^^^^

如果

.. math::

   d_A>R,\quad d_B>R

则需要判断线段 :math:`AB` 是否穿过圆。

.. _fig-circle-triangle-component-outside-no-cross:
.. figure:: fig/circle_triangle_component_outside_no_cross.png

    两个端点都在圆外且线段不穿过圆

如果线段 :math:`AB` 与圆没有交点，或者只在端点外侧对应的直线上与圆相交，
那么该边对圆内区域的贡献是一个扇形, 如 :numref:`fig-circle-triangle-component-outside-no-cross` 所示：

.. math::

   \operatorname{SignedOriginTriArea}(A,B,R)
   =
   A_{\text{sector}}(A,B)

如果线段 :math:`AB` 穿过圆，则存在两个交点 :math:`K_1`、:math:`K_2`。
沿有向线段从 :math:`A` 到 :math:`B`，它们满足

.. math::

   A \rightarrow K_1 \rightarrow K_2 \rightarrow B

线段可以分成圆外、圆内、圆外三段。如 :numref:`fig-circle-triangle-component-outside-cross` 所示。

.. _fig-circle-triangle-component-outside-cross:
.. figure:: fig/circle_triangle_component_outside_cross.png

    两个端点都在圆外且线段穿过圆

此时面积贡献为

.. math::

   \operatorname{SignedOriginTriArea}(A,B,R)
   =
   A_{\text{sector}}(A,K_1)
   +A_\triangle(K_1,K_2)
   +A_{\text{sector}}(K_2,B)


一个端点在圆内，一个端点在圆外
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

一个端点在圆内、另一个端点在圆外的几何关系如
:numref:`fig-circle-triangle-component-one-inside` 所示。

.. _fig-circle-triangle-component-one-inside:
.. figure:: fig/circle_triangle_component_one_inside.png

    一个端点在圆内、一个端点在圆外时的圆心三角形

如果 :math:`A` 在圆内、:math:`B` 在圆外，即

.. math::

   d_A\le R,\quad d_B>R

设线段 :math:`AB` 与圆周的交点为 :math:`K`。
沿有向线段从 :math:`A` 到 :math:`B`，线段被分为圆内段 :math:`AK`
和圆外段 :math:`KB`。
此时面积贡献为

.. math::

   \operatorname{SignedOriginTriArea}(A,B,R)
   =
   A_\triangle(A,K)
   +A_{\text{sector}}(K,B)

如果 :math:`A` 在圆外、:math:`B` 在圆内，则同样设交点为 :math:`K`，
沿有向线段从 :math:`A` 到 :math:`B` 有

.. math::

   A \rightarrow K \rightarrow B

此时面积贡献为

.. math::

   \operatorname{SignedOriginTriArea}(A,B,R)
   =
   A_{\text{sector}}(A,K)
   +A_\triangle(K,B)


关键计算公式
-----------

扇形夹角的计算方法
^^^^^^^^^^^^^^^^^^^

有向夹角可以通过 :math:`\operatorname{atan2}` 计算。
先令

.. math::

   \theta_A=\operatorname{atan2}(y_A,x_A),\quad
   \theta_B=\operatorname{atan2}(y_B,x_B)

则

.. math::

   \Delta\theta=\theta_B-\theta_A

为了总是取从 :math:`OA` 到 :math:`OB` 的较短有向圆弧，
需要把 :math:`\Delta\theta` 归一化到 :math:`[-\pi,\pi]`：

.. math::

   \Delta\theta =
   \begin{cases}
   \Delta\theta-2\pi, & \Delta\theta>\pi,\\
   \Delta\theta+2\pi, & \Delta\theta<-\pi,\\
   \Delta\theta, & \text{otherwise}
   \end{cases}



线段与圆相交的计算方法
^^^^^^^^^^^^^^^^^^^^^^

线段与圆的交点可以使用参数方程求出。
设

.. math::

   P(t)=A+t(B-A),\quad 0\le t\le 1

记

.. math::

   \Delta x=x_B-x_A,\quad \Delta y=y_B-y_A

代入圆方程 :math:`x^2+y^2=R^2`，得到

.. math::

   (x_A+t\Delta x)^2+(y_A+t\Delta y)^2=R^2

也就是关于 :math:`t` 的二次方程

.. math::

   a t^2+b t+c=0

其中

.. math::

   a=\Delta x^2+\Delta y^2

.. math::

   b=2(x_A\Delta x+y_A\Delta y)

.. math::

   c=x_A^2+y_A^2-R^2

判别式为

.. math::

   D=b^2-4ac

当 :math:`D<0` 时，线段所在直线与圆没有交点。
当 :math:`D\ge 0` 时，候选交点参数为

.. math::

   t_\pm=\frac{-b\pm\sqrt{D}}{2a}

只有满足 :math:`0\le t_\pm\le 1` 的参数才对应线段上的交点。
如果存在两个线段交点，需要按 :math:`t` 从小到大排序，得到
:math:`K_1` 和 :math:`K_2`。

计算实例
----------------

例子1：三角形完全在圆内
^^^^^^^^^^^^^^^^^^^^^^^^

三角形完全在圆内，如 :numref:`fig-circle-triangle-area-case1` 所示。

.. _fig-circle-triangle-area-case1:
.. figure:: fig/circle_triangle_area_case1.png

    例子1：三角形完全在圆内


例子2：三角形完全在圆外但包围了部分圆弧
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

定义三角形顶点为, :math:`P_1=(0.,0.)`, :math:`P_2=(2.0,0.5)`, :math:`P_3=(0.5,2.0)`。
定义圆心为 :math:`(0.5,0.5)`，半径为 :math:`1`。
三角形完全在圆外但包围了部分圆弧，如 :numref:`fig-circle-triangle-area-case2` 所示。

.. _fig-circle-triangle-area-case2:
.. figure:: fig/circle_triangle_area_case2.png

    例子2：三角形边 :math:`P_2P_3` 不穿过圆时的相交区域


例子3：三角形边穿过圆
^^^^^^^^^^^^^^^^^^^^^^

三角形的一条边穿过圆形，如 :numref:`fig-circle-triangle-area-case3` 所示。

.. _fig-circle-triangle-area-case3:
.. figure:: fig/circle_triangle_area_case3.png

    例子3：三角形边 :math:`P_2P_3` 穿过圆时的相交区域


例子4：一个端点在圆内，一个端点在圆外
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

定义三角形顶点为, :math:`P_1=(0.,0.)`, :math:`P_2=(1.8,0.2)`, :math:`P_3=(0.7,1.0)`。
定义圆心为 :math:`(0.5,0.5)`，半径为 :math:`1`。
其中 :math:`P_2` 在圆外，:math:`P_3` 在圆内，边 :math:`P_2P_3` 与圆周有一个交点，
如 :numref:`fig-circle-triangle-area-case4` 所示。

.. _fig-circle-triangle-area-case4:
.. figure:: fig/circle_triangle_area_case4.png

    例子4：边 :math:`P_2P_3` 的一个端点在圆内，另一个端点在圆外


二维计算流程
------------

实际计算圆与三角形相交面积时，可以按如下步骤处理：

#. 将圆心平移到坐标原点。
#. 按给定顶点顺序构造三条有向边：
   :math:`P_1P_2`、:math:`P_2P_3`、:math:`P_3P_1`。
#. 对每条有向边调用
   :math:`\operatorname{SignedOriginTriArea}(P_i,P_{i+1},R)`。
#. 对三条边的有向贡献求和，得到 :math:`A_{\text{signed}}`。
#. 取绝对值得到圆与三角形的相交面积：
   :math:`A=|A_{\text{signed}}|`。

这个流程自然覆盖以下情况：

#. 如果三角形完全在圆内，则结果就是三角形面积。
#. 如果三角形完全在圆外但包围了部分圆弧，则面积由扇形贡献给出。
#. 如果三角形边穿过圆，则交点会把边贡献分解为三角形面积和扇形面积。
#. 如果边与圆相切，切点没有面积贡献，可以按不穿过圆处理。


小结
----

圆与三角形的相交面积可以通过有向边界积分的思想计算。
先把坐标系平移到圆心，再把三角形分解为三条有向边。
每条边只需要处理一个圆心三角形与圆的交集：
圆内部分使用有向三角形面积，圆外部分使用有向扇形面积。

这种方法避免了显式构造复杂的相交多边形，
也能自然处理顶点在圆内、顶点在圆外以及边穿过圆等情况。
