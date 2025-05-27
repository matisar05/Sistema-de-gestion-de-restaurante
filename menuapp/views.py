# menuapp/views.py
from django.shortcuts import render, get_object_or_404, redirect
from .models import Producto, Mesa, FranjaHoraria, Pedido, Calificacion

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
        pedido = Pedido.objects.create(usuario=request.user)
        for p in productos:
            qty = int(request.POST.get(f'qty_{p.id}', 0))
            if qty > 0:
                pedido.productos.add(p)
        return render(request, 'menuapp/crear_pedido.html',
                      {'productos': productos, 'exito': True})
    return render(request, 'menuapp/crear_pedido.html',
                  {'productos': productos})

def reservar_mesa(request):
    mesas   = Mesa.objects.filter(llena=False)
    franjas = FranjaHoraria.objects.all()
    if request.method == 'POST':
        mesa = get_object_or_404(Mesa, id=request.POST['mesa'])
        slot = get_object_or_404(FranjaHoraria, id=request.POST['slot'])
        # crear reserva
        mensaje = "¡Reserva realizada!"
        return render(request, 'menuapp/reservar_mesa.html',
                      {'mesas': mesas, 'franjas': franjas, 'mensaje': mensaje})
    return render(request, 'menuapp/reservar_mesa.html',
                  {'mesas': mesas, 'franjas': franjas})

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
