from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView, LogoutView   # ← importados

urlpatterns = [
    path('admin/', admin.site.urls),

    # rutas de tu aplicación principal
    path('', include('menuapp.urls')),

    # ----- autenticación -----
    path('login/',  LoginView.as_view(),  name='login'),
    path('logout/', LogoutView.as_view(next_page='home'), name='logout'),
]
