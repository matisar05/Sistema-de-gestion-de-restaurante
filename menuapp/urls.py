from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .views import HomeView
from .views import PerfilView
from django.contrib.auth import logout
from django.contrib import messages
from django.shortcuts import redirect


#Metodo para que no de error al cerrar sesion
def cerrar_sesion(request):
    logout(request)
    messages.success(request, "Sesión cerrada correctamente.")
    return redirect('home')


urlpatterns = [
    path('', HomeView.as_view(), name='home'), 
    path('productos/', views.productos_view, name='productos'),
    path('productos/<int:producto_id>/', views.producto_detalle_view, name='producto_detalle'),
    path('pedido/crear/', views.crear_pedido, name='crear_pedido'),
    path('reservar/', views.reservar, name='reservar'),
    path('producto/<int:producto_id>/calificar/', views.calificar_producto, name='calificar_producto'),
    path('perfil/', PerfilView.as_view(), name='perfil'),

    # Auth
    path('login/',  auth_views.LoginView.as_view(template_name='registration/login.html'),  name='login'),
    path('logout/', cerrar_sesion, name='logout'),
]

urlpatterns += [
    path('password_reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
]
