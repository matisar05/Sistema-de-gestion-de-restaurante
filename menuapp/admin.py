from django.contrib import admin
from .models import Producto, Mesa, FranjaHoraria, Reserva

admin.site.register(Producto)
admin.site.register(Mesa)
admin.site.register(FranjaHoraria)
admin.site.register(Reserva)