from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User, Group
from menuapp.models import Pedido, Reserva, Producto, Mesa, FranjaHoraria
from django.contrib.messages import get_messages

class TestGestionarPedidosView(TestCase):
    def setUp(self):
        self.group_cajero, created = Group.objects.get_or_create(name='Cajero')
        self.user = User.objects.create_user(username='cajero', password='password')
        self.user.groups.add(self.group_cajero)
        self.user.save()

        # Crear un pedido para testear
        self.pedido = Pedido.objects.create(usuario=self.user, estado='Pendiente')

    def test_gestionar_pedidos_view(self):
        self.client.login(username='cajero', password='password')
        response = self.client.get(reverse('admin_gestionar_pedidos'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Pendiente')
        self.assertContains(response, self.pedido.id)

    def test_crear_usuario_sin_permisos(self):
    # Crear un usuario sin permisos de administrador o cajero
        user = User.objects.create_user(username='user', password='password')
        self.client.login(username='user', password='password')
        response = self.client.get(reverse('admin_gestionar_pedidos'))
        self.assertEqual(response.status_code, 403)

class TestGestionarReservaView(TestCase):
    def setUp(self):
        # Crear grupo de administrador
        self.group_admin, created = Group.objects.get_or_create(name='Administrador')
        self.user = User.objects.create_user(username='admin', password='password')
        self.user.groups.add(self.group_admin)
        self.user.save()

        # Crear una franja horaria
        self.franja_horaria = FranjaHoraria.objects.create(
            nombre="Mañana", 
            hora_inicio="08:00", 
            hora_fin="10:00"
        )

        # Crear una reserva con hora de inicio y fin
        self.reserva = Reserva.objects.create(
            usuario=self.user, 
            estado='Pendiente', 
            fecha='2025-07-01', 
            franja_horaria=self.franja_horaria, 
            hora_inicio="07:00", 
            hora_fin="11:00"
        )

    def test_gestionar_reserva_view_get(self):
        # Iniciar sesión como admin
        self.client.login(username='admin', password='password')
        response = self.client.get(reverse('gestionar_reserva', args=[self.reserva.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Pendiente')

    def test_post_aceptar_reserva(self):
        self.client.login(username='admin', password='password')
        response = self.client.post(
            reverse('gestionar_reserva', args=[self.reserva.id]), 
            {'accion': 'aceptar'}
        )

        # Verificamos que la reserva ha sido aceptada
        self.reserva.refresh_from_db()
        self.assertEqual(self.reserva.estado, 'Aceptada')

        # Verificamos que la redirección sea correcta
        self.assertRedirects(response, reverse('panel_admin'))

    def test_post_rechazar_reserva(self):
        self.client.login(username='admin', password='password')
        response = self.client.post(
            reverse('gestionar_reserva', args=[self.reserva.id]), 
            {'accion': 'rechazar'}
        )
        self.reserva.refresh_from_db()
        self.assertEqual(self.reserva.estado, 'Rechazada')
        self.assertRedirects(response, reverse('panel_admin'))



class TestCrearProductoView(TestCase):
    def setUp(self):
        self.group_admin, created = Group.objects.get_or_create(name='Administrador')
        self.user = User.objects.create_user(username='admin', password='password')
        self.user.groups.add(self.group_admin)
        self.user.save()

    def test_crear_producto_view(self):
        self.client.login(username='admin', password='password')
        response = self.client.get(reverse('admin_crear_producto'))
        self.assertEqual(response.status_code, 200)

def test_post_crear_producto(self):
    self.client.login(username='admin', password='password')
    data = {
        'nombre': 'Producto Test',
        'descripcion': 'Descripción del producto',
        'descripcion_ing': 'Product description in English',
        'precio': 100.0,
        'stock': 10,    
        'disponible': True
    }
    response = self.client.post(reverse('admin_crear_producto'), data)
    self.assertEqual(response.status_code, 302)
    self.assertEqual(Producto.objects.count(), 1)
    producto = Producto.objects.first()
    self.assertEqual(producto.nombre, 'Producto Test')

class TestEliminarProductoView(TestCase):
    def setUp(self):
        self.group_admin, created = Group.objects.get_or_create(name='Administrador')
        self.user = User.objects.create_user(username='admin', password='password')
        self.user.groups.add(self.group_admin)
        self.user.save()

        # Crear producto
        self.producto = Producto.objects.create(nombre="Producto de prueba", descripcion="Descripción", precio=50, stock=5)

    def test_delete_producto(self):
        self.client.login(username='admin', password='password')
        response = self.client.delete(reverse('admin_eliminar_producto', args=[self.producto.id]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Producto.objects.count(), 0)

class TestEliminarMesaView(TestCase):
    def setUp(self):
        self.group_admin, created = Group.objects.get_or_create(name='Administrador')
        self.user = User.objects.create_user(username='admin', password='password')
        self.user.groups.add(self.group_admin)
        self.user.save()

        # Crear mesa
        self.mesa = Mesa.objects.create(numero=1, capacidad=4)

    def test_delete_mesa(self):
        self.client.login(username='admin', password='password')
        response = self.client.delete(reverse('admin_eliminar_mesa', args=[self.mesa.id]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Mesa.objects.count(), 0)
