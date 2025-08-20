from django.db import models
from django.contrib.auth.models import User
from datetime import *
from django.db.models.signals import post_save
from django.dispatch import receiver

# --- CATEGORÍA ---
class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

# --- RELACIÓN INTERMEDIA ENTRE PRODUCTO Y CATEGORÍA ---
class ProductoCategoria(models.Model):
    producto = models.ForeignKey('Producto', on_delete=models.CASCADE)
    categoria = models.ForeignKey('Categoria', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('producto', 'categoria')

    def __str__(self):
        return self.producto.nombre + ' - ' + self.categoria.nombre

# --- PRODUCTO ---
class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    descripcion_ing = models.TextField()
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    disponible = models.BooleanField(default=True)
    categorias = models.ManyToManyField(Categoria, through='ProductoCategoria', related_name='productos')
    

    def __str__(self):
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

    def clean(self):
        from django.core.exceptions import ValidationError
        pedidos = Pedido.objects.filter(usuario=self.usuario, productos=self.producto)
        if not pedidos.exists():
            raise ValidationError('No puedes calificar un producto que no compraste.')

    class Meta:
        unique_together = ('usuario', 'producto')

# --- FRANJA HORARIA ---
class FranjaHoraria(models.Model):
    nombre = models.CharField(max_length=100)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    def __str__(self):
        return f"{self.nombre} ({self.hora_inicio} - {self.hora_fin})"


# --- MESA ---
class Mesa(models.Model):
    numero = models.IntegerField(unique=True)
    capacidad = models.IntegerField()
    llena = models.BooleanField(default=False)
    franjas = models.ManyToManyField('FranjaHoraria', related_name='mesas')
    
    def __str__(self):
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
    fecha = models.DateField()  # importante
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    estado = models.CharField(max_length=10, choices=ESTADOS_RESERVA, default='Pendiente')
    creada_el = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Si solo se elige hora_inicio y la duración es fija (ej: 2h), podemos setear hora_fin
        if not self.hora_fin and self.hora_inicio:
            dt_inicio = datetime.combine(self.fecha, self.hora_inicio)
            dt_fin = dt_inicio + timedelta(hours=2)
            self.hora_fin = dt_fin.time()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Reserva de {self.usuario.username} para el {self.fecha} de {self.hora_inicio} a {self.hora_fin}, en la mesa {', '.join(str(mesa.numero) for mesa in self.mesas.all())}"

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

    def __str__(self):
        return self.titulo

# --- NOTIFICACIÓN - USUARIO ---
class NotificacionUsuario(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    notificacion = models.ForeignKey(Notificacion, on_delete=models.CASCADE)
    leida = models.BooleanField(default=False)

    def __str__(self):
            return self.notificacion.titulo + ' - ' + self.usuario.username
    
    def marcar_como_leida(self): # Marca la notificación como leída
        self.leida = True
        self.save()
    
    @receiver(post_save, sender=Notificacion)
    def enviar_notificacion_a_todos(sender, instance, created, **kwargs): #**kwargs permite recibir argumentos adicionales
        if created:
            for user in User.objects.filter(is_active=True):
                NotificacionUsuario.objects.create(
                    usuario=user,
                    notificacion=instance
                )

    class Meta: # Define la relación única entre usuario y notificación
        unique_together = ('usuario', 'notificacion')      

