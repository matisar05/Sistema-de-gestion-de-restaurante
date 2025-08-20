from django.urls import path
from django.contrib.auth import views as auth_views
from django.contrib.auth import logout
from django.contrib import messages
from django.shortcuts import redirect
from . import views

from .views import (
    HomeView, PerfilView, MarcarNotificacionComoLeidaView,
    CrearPedidoView, ProductosView, ProductoDetalleView,
    ReservarView, CalificarProductoView, VerNotificacionesView,
    LoginView, RegistroView, HistorialPedidosView
)

def cerrar_sesion(request):
    logout(request)
    messages.success(request, "Sesión cerrada correctamente.")
    return redirect('home')

def redirigir_login(request):
    return redirect('login')

urlpatterns = [
    path('', HomeView.as_view(), name='home'),

    path('productos/', ProductosView.as_view(), name='productos'),
    path('productos/<int:producto_id>/', ProductoDetalleView.as_view(), name='producto_detalle'),
    path('productos/<int:producto_id>/calificar/', CalificarProductoView.as_view(), name='calificar_producto'),

    path('pedido/crear/', CrearPedidoView.as_view(), name='crear_pedido'),
    path('historial_pedidos/', HistorialPedidosView.as_view(), name='historial_pedidos'),

    path('reservar/', ReservarView.as_view(), name='reservar'),

    path('perfil/', PerfilView.as_view(), name='perfil'),
    path('notificaciones/', VerNotificacionesView.as_view(), name='ver_notificaciones'),
    path('notificacion/leida/<int:pk>/', MarcarNotificacionComoLeidaView.as_view(), name='marcar_notificacion_como_leida'),

    path('login/', LoginView.as_view(), name='login'),
    path('register/', RegistroView.as_view(), name='register'),
    path('logout/', cerrar_sesion, name='logout'),

    path('password_reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
]
