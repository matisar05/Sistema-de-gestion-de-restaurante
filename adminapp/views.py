from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import TemplateView, View, ListView, CreateView, UpdateView, DeleteView
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.urls import reverse_lazy
from menuapp.models import Reserva, Mesa, Pedido, Notificacion, Producto
from .forms import ProductoForm
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.contrib.auth.views import redirect_to_login


class CajeroOrAdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.groups.filter(name__in=['Administrador','Cajero']).exists()

class GestionarPedidosView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, TemplateView):
    template_name = 'adminapp/gestionar_pedidos.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['pedidos'] = Pedido.objects.exclude(estado='Entregado').order_by('-id')
        return context
    
# PANEL ADMIN
class PanelAdminView(LoginRequiredMixin, TemplateView):
    template_name = 'adminapp/panel.html'

    def dispatch(self, request, *args, **kwargs):
        user = request.user
        grupos = list(user.groups.values_list('name', flat=True))
        if 'Administrador' not in grupos and 'Cajero' not in grupos:
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        grupos = list(user.groups.values_list('name', flat=True))
        context['es_admin'] = 'Administrador' in grupos
        context['es_cajero'] = 'Cajero' in grupos
        context['reservas_pendientes'] = Reserva.objects.filter(estado='Pendiente')
        return context


# GESTIONAR RESERVAS
class GestionarReservaView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, TemplateView):
    template_name = 'adminapp/gestionar_reserva.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        reserva_id = self.kwargs['reserva_id']
        context['reserva'] = get_object_or_404(Reserva, id=reserva_id)
        return context

    def post(self, request, *args, **kwargs):
        reserva_id = self.kwargs['reserva_id']
        reserva = get_object_or_404(Reserva, id=reserva_id)
        accion = request.POST.get('accion')

        if accion == 'aceptar':
            reserva.estado = 'Aceptada'
            mensaje = f"Tu reserva del {reserva.fecha} fue aceptada."
            titulo = "Reserva Aceptada"
        elif accion == 'rechazar':
            reserva.estado = 'Rechazada'
            mensaje = f"Tu reserva del {reserva.fecha} fue rechazada."
            titulo = "Reserva Rechazada"
        else:
            mensaje = None

        if mensaje:
            reserva.save()
            noti = Notificacion.objects.create(titulo=titulo, mensaje=mensaje)
            noti.usuarios.add(reserva.usuario)
            messages.success(request, f"Reserva actualizada a {reserva.estado}.")

        return redirect('panel_admin')


# LISTAR MESAS
class ListarMesasView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, ListView):
    model = Mesa
    template_name = 'adminapp/listar_mesas.html'
    context_object_name = 'mesas'


# FORMULARIO CREAR MESA
from .forms import MesaForm  # Asegúrate de tener creado este forms.py en adminapp

class CrearMesaView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, CreateView):
    model = Mesa
    form_class = MesaForm
    template_name = 'adminapp/crear_editar_mesa.html'
    success_url = reverse_lazy('admin_mesas')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Crear Mesa'
        return context


# FORMULARIO EDITAR MESA
class EditarMesaView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, UpdateView):
    model = Mesa
    form_class = MesaForm
    template_name = 'adminapp/crear_editar_mesa.html'
    success_url = reverse_lazy('admin_mesas')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo_pagina'] = 'Editar Mesa'
        return context


# CONFIRMAR ELIMINAR MESA
class EliminarMesaView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, DeleteView):
    model = Mesa
    template_name = 'adminapp/eliminar_mesa.html'
    success_url = reverse_lazy('admin_mesas')

#Si no les gusta que desaparezcan los pedidos entregados al cajero o al admin cambian toda la linea que dice context pedidos por esta:context['pedidos'] = Pedido.objects.all().order_by('-id')

# ACTUALIZAR ESTADO DE PEDIDO
class CambiarEstadoPedidoView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, View):
    def post(self, request, pedido_id):
        pedido = get_object_or_404(Pedido, id=pedido_id)
        nuevo_estado = request.POST.get('nuevo_estado')

        if nuevo_estado in ['Pendiente', 'En preparación', 'Listo', 'Entregado']:
            pedido.estado = nuevo_estado
            pedido.save()

            # Crear notificación para el cliente
            notificacion = Notificacion.objects.create(
                titulo="Estado de pedido actualizado",
                mensaje=f"Tu pedido #{pedido.id} ha sido actualizado a estado: {nuevo_estado}."
            )
            notificacion.usuarios.add(pedido.usuario)

            messages.success(request, f"El estado del pedido #{pedido.id} fue actualizado a {nuevo_estado}.")
        else:
            messages.error(request, "Estado no válido.")

        return redirect('admin_gestionar_pedidos')

class EliminarPedidoView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, DeleteView):
    model = Pedido
    template_name = 'adminapp/eliminar_pedido.html'  # crea este template
    context_object_name = 'pedido'
    success_url = reverse_lazy('admin_gestionar_pedidos')

    # Opcional: puedes personalizar el mensaje de confirmación
    def delete(self, request, *args, **kwargs):
        pedido = self.get_object()
        messages.success(request, f"Pedido #{pedido.id} eliminado correctamente.")
        return super().delete(request, *args, **kwargs)

# --- Gestión Productos ---

class GestionarProductosView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, ListView):
    model = Producto
    template_name = 'adminapp/gestionar_productos.html'
    context_object_name = 'productos'

class CrearProductoView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'adminapp/crear_editar_producto.html'
    success_url = reverse_lazy('admin_gestionar_productos')

    def form_valid(self, form):
        print(form.errors)  # Esto imprimirá cualquier error de validación del formulario
        messages.success(self.request, f"Producto «{form.instance.nombre}» creado correctamente.")
        return super().form_valid(form)
    
    def post(self, request, *args, **kwargs):
        print(request.POST)  # Imprime los datos enviados para asegurarte de que el formulario se está enviando correctamente
        return super().post(request, *args, **kwargs)

class EditarProductoView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, TemplateView):
    template_name = 'adminapp/crear_editar_producto.html'
    success_url = reverse_lazy('admin_gestionar_productos')

    def get_context_data(self, **kwargs):
        # Proporcionamos el form con la instancia existente
        form = ProductoForm(instance=self.get_producto())
        return {'form': form}

    def get_producto(self):
        return Producto.objects.get(pk=self.kwargs['pk'])

    def post(self, request, *args, **kwargs):
        producto = self.get_producto()
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, f"Producto «{producto.nombre}» actualizado correctamente.")
            return redirect(self.success_url)
        # En caso de fallo validación, también redirigimos con 302
        messages.error(request, "Hubo un error al actualizar el producto.")
        return redirect(self.success_url)

class EliminarProductoView(LoginRequiredMixin, CajeroOrAdminRequiredMixin, DeleteView):
    model = Producto
    template_name = 'adminapp/eliminar_producto.html'
    success_url = reverse_lazy('admin_gestionar_productos')

    def delete(self, request, *args, **kwargs):
        prod = self.get_object()
        messages.success(request, f"Producto «{prod.nombre}» eliminado correctamente.")
        return super().delete(request, *args, **kwargs)