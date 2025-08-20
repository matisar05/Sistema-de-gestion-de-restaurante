from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import TemplateView, DetailView, View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login as auth_login
from .models import Producto, Pedido, Mesa, FranjaHoraria, Calificacion, Reserva, Categoria, NotificacionUsuario
from .forms import RegistroUsuarioForm
from datetime import datetime, timedelta, date
from django.urls import reverse_lazy
from django.views.generic.edit import FormView
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Case, When, IntegerField, Prefetch
from collections import OrderedDict

class HomeView(LoginRequiredMixin, TemplateView):
    template_name = 'menuapp/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        nuevas_notificaciones = 0
        if self.request.user.is_authenticated:
            nuevas_notificaciones = self.request.user.notificaciones.through.objects.filter(
                usuario=self.request.user, leida=False
            ).count()
        context['nuevas_notificaciones'] = nuevas_notificaciones
        return context

class CrearPedidoView(LoginRequiredMixin, TemplateView):
    template_name = 'menuapp/crear_pedido.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # 1) Define el orden deseado (coincide con nombres en tu BD)
        orden = ['Entradas', 'Plato principal', 'Bebidas', 'Postres']

        # 2) Anota y ordena las categorías según ese índice
        categorias_qs = (
            Categoria.objects
            .annotate(
                orden_custom=Case(
                    *[When(nombre=cat, then=pos) for pos, cat in enumerate(orden)],
                    default=len(orden),
                    output_field=IntegerField(),
                )
            )
            .order_by('orden_custom')
        )

        # 3) Construye un OrderedDict para preservar el orden
        categorias = OrderedDict()
        for categoria in categorias_qs:
            productos = (
                Producto.objects
                .filter(disponible=True, categorias=categoria)
                .order_by('nombre')
            )
            categorias[categoria] = productos

        context['categorias'] = categorias
        return context
    def post(self, request, *args, **kwargs):
        seleccionados = request.POST.getlist('productos')
        if not seleccionados:
            messages.error(request, "Debes seleccionar al menos un producto.")
            return redirect('crear_pedido')

        productos_seleccionados = Producto.objects.filter(
            id__in=seleccionados,
            disponible=True
        )
        if not productos_seleccionados.exists():
            messages.error(request, "Ninguno de los productos seleccionados está disponible.")
            return redirect('crear_pedido')

        # CREAMOS el pedido SIN 'confirmado'
        pedido = Pedido.objects.create(usuario=request.user)

        # Le asignamos los productos seleccionados
        pedido.productos.set(productos_seleccionados)
        pedido.save()  # guarda el ManyToMany

        messages.success(request, "Pedido realizado correctamente.")
        return redirect('home')



class ProductosView(TemplateView):
    template_name = 'menuapp/productos.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        orden = ['Entradas', 'Plato principal', 'Bebidas', 'Postres']
        categorias = (
            Categoria.objects
            .annotate(
                orden_custom=Case(
                    *[When(nombre=cat, then=pos) for pos, cat in enumerate(orden)],
                    default=len(orden),
                    output_field=IntegerField(),
                )
            )
            .order_by('orden_custom')
            .prefetch_related(
                Prefetch(
                    'productos',
                    queryset=Producto.objects.filter(disponible=True),
                    to_attr='productos_disponibles'
                )
            )
        )

        context['categorias'] = categorias
        return context



class ProductoDetalleView(DetailView):
    model = Producto
    template_name = 'menuapp/producto_detalle.html'
    context_object_name = 'producto'
    pk_url_kwarg = 'producto_id'


class ReservarView(LoginRequiredMixin, TemplateView):
    template_name = 'menuapp/reservar.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Orden fijo de franjas
        orden = ['Desayuno', 'Almuerzo', 'Merienda', 'Cena']
        context['franjas'] = (
            FranjaHoraria.objects
            .annotate(
                orden_custom=Case(
                    *[When(nombre=nombre, then=idx) for idx, nombre in enumerate(orden)],
                    default=len(orden),
                    output_field=IntegerField(),
                )
            )
            .order_by('orden_custom')
        )
        context['mesas'] = Mesa.objects.all()
        return context

    def post(self, request, *args, **kwargs):
        user = request.user

        # ¿Ya tiene una reserva pendiente?
        if Reserva.objects.filter(usuario=user, estado__iexact='Pendiente').exists():
            messages.error(request, "Ya tienes una reserva pendiente. Debes esperar respuesta antes de hacer otra.")
            return redirect('home')

        mesa_id = request.POST.get('mesa')
        franja_id = request.POST.get('franja')
        fecha_str = request.POST.get('fecha')

        # Validar fecha
        try:
            fecha_obj = datetime.strptime(fecha_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            messages.error(request, "Fecha inválida.")
            return redirect('reservar')

        hoy = date.today()
        if fecha_obj < hoy:
            messages.error(request, "No puedes reservar para fechas pasadas.")
            return redirect('reservar')

        # Obtener franja y validar hora
        try:
            franja = FranjaHoraria.objects.get(id=franja_id)
        except FranjaHoraria.DoesNotExist:
            messages.error(request, "Franja horaria inválida.")
            return redirect('reservar')

        ahora = datetime.now().time()
        if fecha_obj == hoy and franja.hora_inicio <= ahora:
            messages.error(request, "Esa franja horaria ya pasó. Elige otra.")
            return redirect('reservar')

        # Obtener mesa
        try:
            mesa = Mesa.objects.get(id=mesa_id)
        except Mesa.DoesNotExist:
            messages.error(request, "Mesa inválida.")
            return redirect('reservar')

        # Calcular hora_fin a partir de la franja
        hora_inicio = franja.hora_inicio
        hora_fin = (datetime.combine(fecha_obj, hora_inicio) + timedelta(hours=2)).time()

        # Comprobar solapamientos
        if Reserva.objects.filter(
            mesas=mesa,
            fecha=fecha_obj,
            hora_inicio__lt=hora_fin,
            hora_fin__gt=hora_inicio,
        ).exists():
            messages.error(request, "Esta mesa ya está reservada en ese horario.")
            return redirect('reservar')

        # Crear la nueva reserva
        reserva = Reserva.objects.create(
            usuario=user,
            franja_horaria=franja,
            estado='Pendiente',
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
            fecha=fecha_obj
        )
        reserva.mesas.add(mesa)

        messages.success(request, "Tu reserva fue creada y está pendiente de confirmación.")
        return redirect('home')
    
    
class CalificarProductoView(LoginRequiredMixin, TemplateView):
    template_name = 'menuapp/calificar_producto.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        producto_id = self.kwargs.get('producto_id')
        producto = get_object_or_404(Producto, id=producto_id)
        calificacion = Calificacion.objects.filter(usuario=self.request.user, producto=producto).first()
        context['producto'] = producto
        context['calificacion'] = calificacion
        return context

    def post(self, request, *args, **kwargs):
        producto_id = self.kwargs.get('producto_id')
        producto = get_object_or_404(Producto, id=producto_id)

        # Validación: el usuario debe haber comprado este producto
        pedidos = Pedido.objects.filter(usuario=request.user, productos=producto)
        if not pedidos.exists():
            calificacion = Calificacion.objects.filter(usuario=request.user, producto=producto).first()
            return render(request, self.template_name, {
                'producto': producto,
                'error': "No puedes calificar un producto que no compraste.",
                'calificacion': calificacion
            })

        # Guardar calificación
        puntuacion = int(request.POST.get('rating', 0))
        comentario = request.POST.get('comment', '').strip()

        if puntuacion < 1 or puntuacion > 5:
            calificacion = Calificacion.objects.filter(usuario=request.user, producto=producto).first()
            return render(request, self.template_name, {
                'producto': producto,
                'error': "La puntuación debe estar entre 1 y 5 estrellas.",
                'calificacion': calificacion
            })

        Calificacion.objects.update_or_create(
            usuario=request.user,
            producto=producto,
            defaults={'puntuacion': puntuacion, 'comentario': comentario}
        )
    
        calificacion = Calificacion.objects.filter(usuario=request.user, producto=producto).first()

        # Asegurándote de que el mensaje se pasa al template
        messages.success(request, "¡Gracias por tu calificación!")
        # aquí redirigimos
        return redirect('producto_detalle', producto.id)




class LoginView(TemplateView):
    template_name = 'registration/login.html'

    def post(self, request, *args, **kwargs):
        login_form = AuthenticationForm(request, data=request.POST)
        if login_form.is_valid():
            user = login_form.get_user()
            auth_login(request, user)
            return redirect('perfil')
        return self.get(request, login_form=login_form)

    def get(self, request, *args, **kwargs):
        login_form = kwargs.get('login_form') or AuthenticationForm()
        return render(request, self.template_name, {'login_form': login_form})


class RegistroView(FormView):
    template_name = 'registration/register.html'
    form_class = RegistroUsuarioForm
    success_url = reverse_lazy('perfil')

    def form_valid(self, form):
        user = form.save()
        auth_login(self.request, user)
        return super().form_valid(form)


class VerNotificacionesView(LoginRequiredMixin, TemplateView):
    template_name = 'menuapp/notificaciones.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['notificaciones'] = NotificacionUsuario.objects.filter(
            usuario=self.request.user
        ).select_related('notificacion').order_by('-notificacion__creada_el')
        return context


class PerfilView(LoginRequiredMixin, TemplateView):
    template_name = 'menuapp/perfil.html'


class MarcarNotificacionComoLeidaView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        pk = self.kwargs.get('pk')
        notificacion_usuario = get_object_or_404(NotificacionUsuario, pk=pk)

        if notificacion_usuario.usuario != request.user:
            raise PermissionDenied()

        notificacion_usuario.marcar_como_leida()
        return redirect('ver_notificaciones')
    
class ProductoDetalleView(DetailView):
    model = Producto
    template_name = 'menuapp/producto_detalle.html'
    context_object_name = 'producto'
    pk_url_kwarg = 'producto_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        producto = self.object
        categoria = producto.categorias.first()

        productos_misma_categoria = Producto.objects.filter(
            categorias=categoria,
            disponible=True
        ).order_by('id').distinct()

        productos_ids = list(productos_misma_categoria.values_list('id', flat=True))
        index = productos_ids.index(producto.id)

        anterior = productos_misma_categoria[index - 1] if index > 0 else None
        siguiente = productos_misma_categoria[index + 1] if index < len(productos_ids) - 1 else None

        context['anterior'] = anterior
        context['siguiente'] = siguiente
        context['promedio'] = producto.calificacion_set.aggregate(Avg('puntuacion'))['puntuacion__avg']
        context['comentarios'] = producto.calificacion_set.all()
        return context

class HistorialPedidosView(LoginRequiredMixin, TemplateView):
    template_name = 'menuapp/historial_pedidos.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Filtra pedidos del usuario autenticado, ordenados por fecha de creación ASCENDENTE
        context['pedidos'] = Pedido.objects.filter(usuario=self.request.user).order_by('-creado_el')
        return context
