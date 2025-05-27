from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.productos_view, name='home'), 
    path('productos/', views.productos_view, name='productos'),
    path('productos/<int:producto_id>/', views.producto_detalle_view, name='producto_detalle'),
    path('pedido/crear/', views.crear_pedido, name='crear_pedido'),
    path('reservar/', views.reservar_mesa, name='reservar_mesa'),
    path('producto/<int:producto_id>/calificar/', views.calificar_producto, name='calificar_producto'),
]

urlpatterns += [
    path('login/',  auth_views.LoginView.as_view(),  name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]