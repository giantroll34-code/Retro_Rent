from django.contrib import admin
from django.utils.safestring import mark_safe
from .models import Articulo, Empleado, Cliente

# Registro de Articulo con soporte para imágenes por URL
class ArticuloAdmin(admin.ModelAdmin):
    
    list_display = ('nombre', 'marca', 'ano', 'ver_imagen')
    
    def ver_imagen(self, obj):
        if obj.imagen_url:
            return mark_safe(f'<img src="{obj.imagen_url}" width="50" style="border-radius:5px;" />')
        return "Sin imagen"
    
    ver_imagen.short_description = 'Vista Previa'

admin.site.register(Articulo, ArticuloAdmin)
admin.site.register(Empleado)
admin.site.register(Cliente)