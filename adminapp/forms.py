from django import forms
from menuapp.models import Mesa, Producto

class MesaForm(forms.ModelForm):
    class Meta:
        model = Mesa
        fields = ['numero', 'capacidad']

class ProductoForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['imagen'].required = False

    class Meta:
        model = Producto
        fields = [
            'nombre',
            'descripcion',
            'descripcion_ing',
            'precio',
            'stock',
            'disponible',
            'imagen',
            'categorias',
        ]
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
            'descripcion_ing': forms.Textarea(attrs={'rows': 3}),
            'categorias': forms.CheckboxSelectMultiple(),
        }
        
