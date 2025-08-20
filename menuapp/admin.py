from django.contrib import admin
from .models import Producto, Mesa, FranjaHoraria, Reserva, Categoria, Reserva, ProductoCategoria, NotificacionUsuario, Notificacion
from django.contrib.auth.models import User

class NotificacionAdmin(admin.ModelAdmin):
    actions = ['enviar_a_todos']

    def enviar_a_todos(self, request, queryset):
        usuarios = User.objects.filter(is_active=True)
        for notificacion in queryset:
            for user in usuarios:
                NotificacionUsuario.objects.get_or_create(
                    usuario=user,
                    notificacion=notificacion
                )
        self.message_user(request, "La(s) notificación(es) se enviaron a todos los usuarios activos.")
    enviar_a_todos.short_description = "Enviar notificación a TODOS los usuarios activos"


admin.site.register(Categoria)
admin.site.register(Producto)
admin.site.register(ProductoCategoria)
admin.site.register(Mesa)
admin.site.register(FranjaHoraria)
admin.site.register(NotificacionUsuario)
admin.site.register(Notificacion, NotificacionAdmin)



