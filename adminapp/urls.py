from django.urls import path
from .views import (
    PanelAdminView, GestionarReservaView, ListarMesasView, CrearMesaView,
    EditarMesaView, EliminarMesaView, GestionarPedidosView, CambiarEstadoPedidoView, EliminarPedidoView,
    GestionarProductosView, CrearProductoView, EditarProductoView, EliminarProductoView
)

urlpatterns = [
    path('panel-admin/', PanelAdminView.as_view(), name='panel_admin'),
    path('gestionar-reserva/<int:reserva_id>/', GestionarReservaView.as_view(), name='gestionar_reserva'),
    path('mesas/', ListarMesasView.as_view(), name='admin_mesas'),
    path('mesas/crear/', CrearMesaView.as_view(), name='admin_crear_mesa'),
    path('mesas/editar/<int:pk>/', EditarMesaView.as_view(), name='admin_editar_mesa'),
    path('mesas/eliminar/<int:pk>/', EliminarMesaView.as_view(), name='admin_eliminar_mesa'),
    path('pedidos/', GestionarPedidosView.as_view(), name='admin_gestionar_pedidos'),
    path('cambiar-estado-pedido/<int:pedido_id>/', CambiarEstadoPedidoView.as_view(), name='admin_cambiar_estado_pedido'),
    path('pedidos/eliminar/<int:pk>/', EliminarPedidoView.as_view(), name='admin_eliminar_pedido'),
    path('productos/', GestionarProductosView.as_view(), name='admin_gestionar_productos'),
    path('productos/crear/', CrearProductoView.as_view(), name='admin_crear_producto'),
    path('productos/editar/<int:pk>/', EditarProductoView.as_view(), name='admin_editar_producto'),
    path('productos/eliminar/<int:pk>/', EliminarProductoView.as_view(), name='admin_eliminar_producto'),
]