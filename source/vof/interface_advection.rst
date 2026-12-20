Interface Advection
=======================


The volume fraction function C is passively advected by the flow field. The advection equation for C is given by:

.. math::
    \frac{\partial C}{\partial t} + \nabla \cdot (\mathbf{u} C) = 0

where :math:`\mathbf{u}` is the velocity field. Moreover, if the ow is incompressible, i.e., :math:`\nabla \cdot \mathbf{u} = 0`, the advection equation can be rewritten as:

.. math::
    \frac{\partial C}{\partial t} + \mathbf{u} \cdot \nabla C = 0

VOF advection techniques are mainly divided in two categories: multidimensional (unsplit schemes) and one-dimensional (split) schemes.


Lagrangian scheme
--------------------

The interface advection is performed separately along each spatial direction via operator splitting. The basic features of the algorithm are depicted

.. list-table::
   :widths: 1 1
   :align: center

   * - .. figure:: fig/interface_advection_velocity_flux.png
          :width: 100%
          :align: center

          Velocity fluxes across the left and right faces of cell :math:`(i,j)`.

     - .. figure:: fig/interface_advection_volume_regions.png
          :width: 100%
          :align: center

          Subcell volume regions used by the split interface advection scheme.




Eulerian scheme
--------------------

