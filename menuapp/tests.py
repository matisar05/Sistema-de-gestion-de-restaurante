from django.test import TestCase
from django.contrib.auth.models import Group, Permission
from django.contrib.auth import get_user_model
from django.urls import reverse
from datetime import datetime, timedelta
from menuapp.models import Categoria, Producto, Pedido, Reserva, Mesa, FranjaHoraria, Notificacion, NotificacionUsuario, Calificacion
from django.db.utils import IntegrityError

User = get_user_model()

# ======================= TESTS DE PERMISOS Y GRUPOS =======================

class GroupPermissionTests(TestCase):
    def test_grupos_creados(self):
        Group.objects.get_or_create(name='Administrador')
        Group.objects.get_or_create(name='Cajero')
        Group.objects.get_or_create(name='Cliente')
        self.assertTrue(Group.objects.filter(name='Administrador').exists())
        self.assertTrue(Group.objects.filter(name='Cajero').exists())
        self.assertTrue(Group.objects.filter(name='Cliente').exists())

    def test_usuario_nuevo_es_cliente_por_defecto(self):
        cliente_group, _ = Group.objects.get_or_create(name='Cliente')
        user = User.objects.create_user(username='Cliente1', email='prueba@gmail.com', password='123456')
        user.groups.add(cliente_group)
        self.assertTrue(user.groups.filter(name='Cliente').exists())


# ======================= TESTS DE PEDIDOS =======================

class PedidoTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cliente1', password='1234')
        self.client.login(username='cliente1', password='1234')
        self.categoria = Categoria.objects.create(nombre='Entrantes')
        self.producto = Producto.objects.create(
            nombre='Papas Fritas', descripcion='Crujientes', precio=500, disponible=True
        )

    def test_crear_pedido(self):
        response = self.client.post(reverse('crear_pedido'), {'productos': [self.producto.id]})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Pedido.objects.filter(usuario=self.user).exists())

    def test_pedido_sin_productos_muestra_error(self):
        response = self.client.post(reverse('crear_pedido'), {'productos': []})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Pedido.objects.filter(usuario=self.user).exists())


# ======================= TESTS DE RESERVAS =======================

class ReservaTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cliente2', password='1234')
        self.client.login(username='cliente2', password='1234')
        self.mesa = Mesa.objects.create(numero=1, capacidad=4)
        self.franja = FranjaHoraria.objects.create(
            nombre="Cena",
            hora_inicio=datetime.strptime("20:00", "%H:%M").time(),
            hora_fin=datetime.strptime("22:00", "%H:%M").time()
        )

    def test_crear_reserva_exitosa(self):
        fecha = (datetime.now() + timedelta(days=1)).date()
        response = self.client.post(reverse('reservar'), {
            'mesa': self.mesa.id,
            'franja': self.franja.id,
            'fecha': fecha.strftime("%Y-%m-%d")
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Reserva.objects.filter(usuario=self.user, fecha=fecha).exists())


# ======================= TESTS DE HISTORIAL DE PEDIDOS =======================

class HistorialPedidosTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cliente3', password='1234')
        self.client.login(username='cliente3', password='1234')
        Pedido.objects.create(usuario=self.user)

    def test_ver_historial_pedidos(self):
        response = self.client.get(reverse('historial_pedidos'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Historial de Pedidos')


# ======================= TESTS DE NOTIFICACIONES =======================

class NotificacionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cliente4', password='1234')
        self.client.login(username='cliente4', password='1234')
        self.notificacion = Notificacion.objects.create(titulo='Prueba', mensaje='Mensaje test')
        self.noti_usuario, _ = NotificacionUsuario.objects.get_or_create(
            usuario=self.user, notificacion=self.notificacion
        )

    def test_ver_notificaciones(self):
        response = self.client.get(reverse('ver_notificaciones'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Prueba')

    def test_marcar_notificacion_como_leida(self):
        response = self.client.post(reverse('marcar_notificacion_como_leida', args=[self.noti_usuario.pk]))
        self.noti_usuario.refresh_from_db()
        self.assertTrue(self.noti_usuario.leida)


# ======================= TESTS DE AUTENTICACIÓN =======================

class SesionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cliente5', password='1234')

    def test_login_correcto(self):
        response = self.client.post(reverse('login'), {'username': 'cliente5', 'password': '1234'})
        self.assertEqual(response.status_code, 302)

    def test_logout(self):
        self.client.login(username='cliente5', password='1234')
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 302)


# ======================= TESTS DE PRODUCTOS =======================

class ProductoTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='cliente6', password='1234')
        self.client.login(username='cliente6', password='1234')
        self.categoria = Categoria.objects.create(nombre='Postres')
        self.producto = Producto.objects.create(
            nombre='Flan Casero', descripcion='Con dulce de leche',
            descripcion_ing='Homemade flan', precio=1500, stock=10, disponible=True
        )
        self.producto.categorias.add(self.categoria)

    def test_ver_productos_por_categoria(self):
        response = self.client.get(reverse('productos'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Postres')
        self.assertContains(response, 'Flan Casero')

    def test_ver_detalle_producto(self):
        response = self.client.get(reverse('producto_detalle', args=[self.producto.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Flan Casero')
        self.assertContains(response, 'Con dulce de leche')


# ======================= VIEW TESTS ESPECÍFICOS =======================

class CreatePedidoViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='u', password='p')
        self.prod = Producto.objects.create(nombre='Prod3', descripcion='', precio=50, disponible=True)
        self.url = reverse('crear_pedido')
        self.client.login(username='u', password='p')

    def test_post_invalid_no_products(self):
        response = self.client.post(self.url, {'productos': []})
        self.assertEqual(response.status_code, 302)

    def test_post_producto_no_disponible(self):
        producto_inactivo = Producto.objects.create(
        nombre='Agotado',
        descripcion='No disponible',
        precio=999,
        disponible=False
        )
        response = self.client.post(reverse('crear_pedido'), {
        'productos': [producto_inactivo.id]
        })
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Pedido.objects.filter(usuario=self.user).exists())


class ReservaViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='u2', password='p2')
        self.client.login(username='u2', password='p2')
        self.mesa = Mesa.objects.create(numero=1, capacidad=2)
        self.franja = FranjaHoraria.objects.create(
            nombre='Cena',
            hora_inicio=datetime.strptime('20:00', '%H:%M').time(),
            hora_fin=datetime.strptime('22:00', '%H:%M').time()
        )

    def test_post_double_reservation(self):
        fecha = (datetime.now() + timedelta(days=1)).date()
        reserva = Reserva.objects.create(
            usuario=self.user,
            fecha=fecha,
            hora_inicio=self.franja.hora_inicio,
            hora_fin=self.franja.hora_fin,
            franja_horaria=self.franja
        )
        reserva.mesas.add(self.mesa)
        data = {'mesa': self.mesa.id, 'franja': self.franja.id, 'fecha': fecha.strftime('%Y-%m-%d')}
        response = self.client.post(reverse('reservar'), data)
        self.assertEqual(response.status_code, 302)


class CalificarProductoViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='u3', password='p3')
        self.prod = Producto.objects.create(
            nombre='Prod4', descripcion='', precio=75, disponible=True
        )
        self.client.login(username='u3', password='p3')

    def test_post_without_purchase(self):
        url = reverse('calificar_producto', args=[self.prod.id])
        response = self.client.post(url, {'rating': 5, 'comment': 'Test'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No puedes calificar un producto que no compraste.')

    def test_post_valid(self):
        pedido = Pedido.objects.create(usuario=self.user)
        pedido.productos.add(self.prod)

        url = reverse('calificar_producto', args=[self.prod.id])
        response = self.client.post(url, {'rating': 4, 'comment': 'Bueno'})
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('producto_detalle', args=[self.prod.id]))
        self.assertTrue(
            Calificacion.objects.filter(usuario=self.user, producto=self.prod).exists()
        )


class MarcarNotificacionUnauthorizedTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='u5', password='p5')
        self.user2 = User.objects.create_user(username='u6', password='p6')
        self.notificacion = Notificacion.objects.create(titulo='T', mensaje='M')

        NotificacionUsuario.objects.filter(usuario=self.user1, notificacion=self.notificacion).delete()

        self.noti_user = NotificacionUsuario.objects.create(
            usuario=self.user1,
            notificacion=self.notificacion
        )
        self.client.login(username='u6', password='p6')

    def test_cannot_mark_other_user_notification(self):
        url = reverse('marcar_notificacion_como_leida', args=[self.noti_user.id])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 403)
