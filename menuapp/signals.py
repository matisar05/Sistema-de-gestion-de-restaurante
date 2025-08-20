from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth import get_user_model
from menuapp.models import Producto, Calificacion, Pedido, Notificacion

User = get_user_model()

# Signal 1: Asignar grupo cliente al crear usuario
@receiver(post_save, sender=User)
def asignar_grupo_cliente(sender, instance, created, **kwargs):
    if created and not instance.is_staff and not instance.is_superuser:
        grupo_cliente, _ = Group.objects.get_or_create(name='Cliente')
        instance.groups.add(grupo_cliente)

# Signal 2: Crear los grupos después de migrate
@receiver(post_migrate)
def create_user_groups(sender, **kwargs):
    admin_group, _ = Group.objects.get_or_create(name='Administrador')
    cajero_group, _ = Group.objects.get_or_create(name='Cajero')
    cliente_group, _ = Group.objects.get_or_create(name='Cliente')

    # Admin: todos los permisos
    admin_group.permissions.set(Permission.objects.all())

    # Cajero: ver y agregar productos y pedidos
    cajero_perms = Permission.objects.filter(
        content_type__model__in=['producto', 'pedido'],
        codename__startswith='view'
    ) | Permission.objects.filter(
        content_type__model__in=['pedido'],
        codename__startswith='add'
    )
    cajero_group.permissions.set(cajero_perms)

    # Cliente: ver productos, pedidos propios, calificaciones y notificaciones, y puede agregar calificaciones
    cliente_perms = Permission.objects.filter(
        content_type__model__in=['producto', 'pedido', 'calificacion', 'notificacion'],
        codename__startswith='view'
    ) | Permission.objects.filter(
        content_type__model__in=['calificacion'],
        codename__startswith='add'
    )
    cliente_group.permissions.set(cliente_perms)
