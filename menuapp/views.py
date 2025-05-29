# menuapp/views.py
from django.shortcuts import render, get_object_or_404, redirect
from .models import Producto, Mesa, FranjaHoraria, Pedido, Calificacion, Reserva
from django.views.generic import TemplateView
from django.contrib import messages
from django.utils import timezone
from datetime import *
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator


class HomeView(TemplateView):
    template_name = 'menuapp/home.html'
# Listado y detalle ya estaban…
def productos_view(request):
    productos = Producto.objects.filter(disponible=True)   # o is_active
    return render(request, 'menuapp/productos.html', {'productos': productos})

def producto_detalle_view(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    return render(request, 'menuapp/producto_detalle.html', {'producto': producto})

def crear_pedido(request):
    productos = Producto.objects.filter(disponible=True)

    if request.method == 'POST':
        seleccionados = request.POST.getlist('productos')

        if not seleccionados:
            messages.error(request, "Debes seleccionar al menos un producto.")
            return redirect('crear_pedido')
        try:
            pedido = Pedido.objects.create(usuario=request.user)
            pedido.productos.set(seleccionados)
            pedido.confirmado = True
            pedido.save()
            messages.success(request, "Pedido realizado correctamente.")
            return redirect('home')
        except Exception as e:
            messages.error(request, f"Hubo un error al guardar el pedido: {str(e)}")
            return redirect('crear_pedido')

    return render(request, 'menuapp/crear_pedido.html', {'productos': productos})


#Vista de reserva
def reservar(request):
    if request.method == 'POST':
        mesa_id = request.POST.get('mesas')  # ← ¡ojo! tu select se llama "mesas"
        franja_id = request.POST.get('franja')
        fecha = request.POST.get('fecha')

        try:
            mesa = Mesa.objects.get(id=mesa_id)
            franja = FranjaHoraria.objects.get(id=franja_id)
        except:
            messages.error(request, "Mesa o franja horaria inválida.")
            return redirect('reservar')

        hora_inicio = franja.hora_inicio
        hora_fin = (datetime.combine(date.today(), hora_inicio) + timedelta(hours=2)).time()

        reservas_existentes = Reserva.objects.filter(
            mesas=mesa,  # ← ¡acá va en plural!
            fecha=fecha,
            hora_inicio__lt=hora_fin,
            hora_fin__gt=hora_inicio,
        )

        if reservas_existentes.exists():
            messages.error(request, "Esta mesa ya está reservada en ese horario.")
            return redirect('reservar')

        reserva = Reserva.objects.create(
            usuario=request.user,
            franja_horaria=franja,
            estado='Pendiente',
            hora_inicio=hora_inicio,
            hora_fin=hora_fin,
            fecha=fecha
        )
        reserva.mesas.add(mesa)  # ← Así se asigna en ManyToMany

        messages.success(request, "Reserva confirmada correctamente.")
        return redirect('home')

    mesas = Mesa.objects.all()
    franjas = FranjaHoraria.objects.all()
    return render(request, 'menuapp/reservar.html', {'mesas': mesas, 'franjas': franjas})



def calificar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        Calificacion.objects.update_or_create(
            usuario=request.user,
            producto=producto,
            defaults={
                'puntuacion': request.POST['rating'],
                'comentario': request.POST.get('comment', ''),
            }
        )
        return render(request, 'menuapp/calificar_producto.html',
                    {'producto': producto, 'mensaje': "¡Gracias por tu calificación!"})
    return render(request, 'menuapp/calificar_producto.html',
                {'producto': producto})
    

@method_decorator(login_required, name='dispatch')
class PerfilView(TemplateView):
    template_name = 'menuapp/perfil.html'


