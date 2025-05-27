from django.db import models
from django.contrib.auth.models import User

# --- CATEGORÍA ---
class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def _str_(self):
        return self.nombre

# --- RELACIÓN INTERMEDIA ENTRE PRODUCTO Y CATEGORÍA ---
class ProductoCategoria(models.Model):
    producto = models.ForeignKey('Producto', on_delete=models.CASCADE)
    categoria = models.ForeignKey('Categoria', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('producto', 'categoria')

# --- PRODUCTO ---
class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    disponible = models.BooleanField(default=True)
    categorias = models.ManyToManyField(Categoria, through='ProductoCategoria', related_name='productos')
    

    def _str_(self):
        return self.nombre

    @classmethod
    def validate(cls, nombre, descripcion, precio):
        errores = {}
        if not nombre:
            errores["nombre"] = "Debe ingresar un nombre."
        if not descripcion:
            errores["descripcion"] = "Debe ingresar una descripción."
        if precio <= 0:
            errores["precio"] = "El precio debe ser mayor a 0."
        return errores

    @classmethod
    def new(cls, nombre, descripcion, precio, stock, imagen):
        errores = cls.validate(nombre, descripcion, precio)
        if errores:
            return False, errores
        cls.objects.create(
            nombre=nombre,
            descripcion=descripcion,
            precio=precio,
            stock=stock,
            imagen=imagen
        )
        return True, None

# --- CALIFICACIÓN ---
class Calificacion(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    puntuacion = models.IntegerField()
    comentario = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('usuario', 'producto')

# --- FRANJA HORARIA ---
class FranjaHoraria(models.Model):
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    def _str_(self):
        return f"{self.hora_inicio} - {self.hora_fin}"

# --- MESA ---
class Mesa(models.Model):
    numero = models.IntegerField(unique=True)
    capacidad = models.IntegerField()
    llena = models.BooleanField(default=False)

    def _str_(self):
        return f"Mesa {self.numero}"

# --- RELACIÓN INTERMEDIA ENTRE MESA Y FRANJA ---
class DisponibilidadMesa(models.Model):
    mesa = models.ForeignKey(Mesa, on_delete=models.CASCADE)
    franja_horaria = models.ForeignKey(FranjaHoraria, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('mesa', 'franja_horaria')

# --- RESERVA ---
class Reserva(models.Model):
    ESTADOS_RESERVA = [
        ('Pendiente', 'Pendiente'),
        ('Aceptada', 'Aceptada'),
        ('Rechazada', 'Rechazada'),
    ]

    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    mesas = models.ManyToManyField(Mesa, related_name="reservas")
    franja_horaria = models.ForeignKey(FranjaHoraria, on_delete=models.CASCADE)
    estado = models.CharField(max_length=10, choices=ESTADOS_RESERVA, default='Pendiente')
    creada_el = models.DateTimeField(auto_now_add=True)

# --- PEDIDO ---
class Pedido(models.Model):
    ESTADOS_PEDIDO = [
        ('Pendiente', 'Pendiente'),
        ('En progreso', 'En progreso'),
        ('Completado', 'Completado'),
        ('Cancelado', 'Cancelado'),
    ]

    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    productos = models.ManyToManyField(Producto, related_name="pedidos")
    estado = models.CharField(max_length=20, choices=ESTADOS_PEDIDO, default='Pendiente')
    creado_el = models.DateTimeField(auto_now_add=True)

# --- NOTIFICACIÓN ---
class Notificacion(models.Model):
    titulo = models.CharField(max_length=200)
    mensaje = models.TextField()
    creada_el = models.DateTimeField(auto_now_add=True)
    usuarios = models.ManyToManyField(User, through='NotificacionUsuario', related_name="notificaciones")

    def _str_(self):
        return self.titulo

# --- NOTIFICACIÓN - USUARIO ---
class NotificacionUsuario(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    notificacion = models.ForeignKey(Notificacion, on_delete=models.CASCADE)
    leida = models.BooleanField(default=False)

    class Meta:
        unique_together = ('usuario', 'notificacion')