from django.contrib import admin
from menuapp.models import Reserva

# 1. Si ya estaba registrado en otro admin (p.ej. menuapp/admin.py), lo desregistramos:
try:
    admin.site.unregister(Reserva)
except admin.sites.NotRegistered:
    pass

# 2. Ahora registramos nuestro ReservaAdmin personalizado:
@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'fecha', 'hora_inicio', 'hora_fin', 'estado')
    list_filter = ('estado', 'fecha')
    search_fields = ('usuario__username',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Excluir las reservas rechazadas
        return qs.exclude(estado__iexact='Rechazada')