import datetime
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.contrib.auth.forms import AuthenticationForm
from .models import Articulo, Empleado, Cliente, Renta, MensajeStaff, Multa
from django.contrib.auth import authenticate, login 
from django.db.models import Count




def es_cliente(user): 
    return user.is_authenticated and hasattr(user, 'cliente')
    
def es_staff(user): 
    return user.is_authenticated and hasattr(user, 'empleado')

def es_cajero_o_admin(user): 
    return es_staff(user) and user.empleado.rol in ['Caja', 'Admin']

def es_admin(user): 
    return es_staff(user) and user.empleado.rol == 'Admin'



def inicio(request): 
    return render(request, 'gestion/inicio.html')

def login_cliente_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)

        if user is not None:
            if hasattr(user, 'cliente'):
                if user.cliente.esta_baneado:
                    messages.error(request, "Tu cuenta está baneada por mal comportamiento.")
                    return render(request, 'gestion/login_cliente.html')
                
               
                login(request, user)
                return redirect('gestion:catalogo')
            else:
                messages.error(request, "PLAYER 1: Este usuario no es un Cliente (es Staff/Admin).")
        else:
            
            messages.error(request, "PLAYER 1: Usuario o contraseña incorrectos.")
     
    return render(request, 'gestion/login_cliente.html')

def login_empleados_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            
         
            grupos_permitidos = ['tecnico', 'caja', 'administrador']
            es_empleado = user.groups.filter(name__in=grupos_permitidos).exists()
            
            if es_empleado or user.is_superuser:
                login(request, user)
               
                return redirect('gestion:dashboard_empleado')
            else:
                messages.error(request, "Acceso denegado. Esta área es exclusiva para personal.")
        else:
            messages.error(request, "Datos incorrectos.")
    else:
        form = AuthenticationForm()

    return render(request, 'gestion/login_empleado.html', {'form': form})
    

def cerrar_sesion(request):
    logout(request)
    return redirect('gestion:inicio')



@login_required
def catalogo(request):
    query = request.GET.get('q', '')
    tipo = request.GET.get('tipo', '')
    articulos = Articulo.objects.all()
    if query:
        articulos = articulos.filter(Q(nombre__icontains=query) | Q(marca__icontains=query))
    if tipo:
        articulos = articulos.filter(tipo=tipo)
    return render(request, 'gestion/catalogo.html', {'articulos': articulos})

@login_required
@user_passes_test(es_cliente)
def perfil_cliente(request):
    cliente = get_object_or_404(Cliente, usuario=request.user)
    rentas = Renta.objects.filter(cliente=cliente)
    puntos = models.IntegerField(default=0)
    esta_baneado = models.BooleanField(default=False)
    context = {
        'cliente': cliente,
        'pendientes': rentas.filter(estado='pendiente'),
        'mochila': rentas.filter(estado='Activa'),
        
    }
    return render(request, 'gestion/perfil_cliente2.html', context)

@login_required
@user_passes_test(es_cliente)
def rentar_articulo(request, articulo_id):
    articulo = get_object_or_404(Articulo, id=articulo_id)
    cliente = request.user.cliente

    ya_en_mochila = Renta.objects.filter(
        cliente=cliente, 
        articulo=articulo, 
        estado='pendiente'
    ).exists()

    if not ya_en_mochila:
  
        Renta.objects.create(
            cliente=cliente,
            articulo=articulo,
            estado='pendiente'
            
        )
        messages.success(request, f"¡{articulo.nombre} se añadió a tu mochila!")
    else:
        messages.info(request, "Ese artículo ya está en tu mochila esperando el pago.")

    return redirect('gestion:catalogo')

@login_required
@user_passes_test(es_cliente)
def pago_online(request):
    cliente = request.user.cliente
    pendientes = Renta.objects.filter(cliente=cliente, estado='pendiente')
    total = sum(r.articulo.precio for r in pendientes)
    return render(request, 'gestion/pago_online.html', {'total': total, 'pendientes': pendientes})

@login_required
@user_passes_test(es_cliente)
def procesar_pago_online(request):
    cliente = request.user.cliente
    if request.method == 'POST':
        rentas = Renta.objects.filter(cliente=cliente, estado='pendiente')
        if request.POST.get('usar_puntos') == 'true' and cliente.puntos >= 500:
            cliente.puntos -= 500
        cliente.puntos += 50
        cliente.save()
        for r in rentas:
            r.estado = 'Activa'
            r.save()
            r.articulo.estado = 'Rentado'
            r.articulo.save()
        messages.success(request, "Pago completado.")
    return redirect('gestion:perfil_cliente')



@login_required
@user_passes_test(es_staff)
def dashboard_empleado(request):
    return render(request, 'staff/dashboard.html', {'empleado': request.user.empleado})

@login_required
@user_passes_test(lambda u: es_staff(u) and u.empleado.rol in ['Tecnico', 'Admin'])
def dashboard_tecnico(request):
    articulos = Articulo.objects.all().order_by('estado')
    return render(request, 'staff/tecnico.html', {'articulos': articulos})

@login_required
@user_passes_test(lambda u: es_staff(u) and u.empleado.rol in ['Caja', 'Admin'])
def dashboard_caja(request):
    context = {
        'pendientes': Renta.objects.filter(estado='pendiente'),
        'activas': Renta.objects.filter(estado='Activa')
    }
    return render(request, 'staff/caja.html', context)

@login_required
@user_passes_test(es_staff)
def chat_staff(request):
    if request.method == 'POST':
        texto = request.POST.get('mensaje')
        if texto:
            MensajeStaff.objects.create(remitente=request.user.empleado, texto=texto)
        return redirect('gestion:chat_staff')
    mensajes = MensajeStaff.objects.all().order_by('-fecha')[:50]
    return render(request, 'staff/chat.html', {'mensajes': mensajes})

@login_required
@user_passes_test(es_cajero_o_admin)
def caja_procesar_pago(request, renta_id):
    renta = get_object_or_404(Renta, id=renta_id)
    if request.method == 'POST':
        cliente = renta.cliente
        if request.POST.get('usar_puntos') == 'on' and cliente.puntos >= 500:
            cliente.puntos -= 500
        cliente.puntos += 50
        cliente.save()
        renta.estado = 'Activa'
        renta.save()
        renta.articulo.estado = 'Rentado'
        renta.articulo.save()
        messages.success(request, "Pago físico registrado.")
    return redirect('gestion:dashboard_caja')

@login_required
@user_passes_test(es_cajero_o_admin)
def caja_recibir_articulo(request, renta_id):
    renta = get_object_or_404(Renta, id=renta_id)
    articulo = renta.articulo
    articulo.estado = 'Disponible'
    articulo.save()
    renta.estado = 'devuelto'
    renta.save()
    messages.success(request, f"{articulo.nombre} devuelto.")
    return redirect('gestion:dashboard_caja')

@login_required
@user_passes_test(lambda u: es_staff(u) and u.empleado.rol in ['Tecnico', 'Admin'])
def cambiar_estado_tecnico(request, articulo_id):
    articulo = get_object_or_404(Articulo, id=articulo_id)
    if request.method == 'POST':
        articulo.estado = request.POST.get('nuevo_estado')
        articulo.save()
    return redirect('gestion:dashboard_tecnico')


@login_required
@user_passes_test(es_admin)
def panel_admin(request):
    ventas_semana = Renta.objects.filter(
        estado='Activa', 
        fecha_salida__gte=timezone.now() - timedelta(days=7)
    )
    context = {
        'ingresos': sum(r.articulo.precio for r in ventas_semana),
        'total_rentas': ventas_semana.count(),
        'clientes': Cliente.objects.all(),
        'reparacion': Articulo.objects.filter(estado='Reparacion')
    }
    return render(request, 'staff/admin.html', context)

@login_required
@user_passes_test(es_admin)
def admin_bloquear_cliente(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    if request.method == 'POST':
        cliente.bloqueado = not cliente.bloqueado
        cliente.motivo_bloqueo = request.POST.get('motivo', 'Falta al reglamento.')
        cliente.save()
    return redirect('gestion:panel_admin')

@login_required
@user_passes_test(es_admin)
def actualizar_puntos(request, cliente_id):
    if request.method == 'POST':
        cliente = get_object_or_404(Cliente, id=cliente_id)
        puntos = request.POST.get('puntos')
        if puntos:
            cliente.puntos = int(puntos)
            cliente.save()
    return redirect('gestion:panel_admin')


@login_required
def checkout_renta(request):
    cliente = getattr(request.user, 'cliente', None)
    
    if not cliente:
        messages.error(request, "ACCESO DENEGADO: Tu usuario no tiene perfil de CLIENTE.")
        return redirect('gestion:inicio') 

    rentas_pendientes = Renta.objects.filter(cliente=cliente, estado='pendiente')
    
    if not rentas_pendientes.exists():
        messages.warning(request, "Tu mochila está vacía.")
        return redirect('gestion:perfil_cliente')

    total = sum(r.articulo.precio for r in rentas_pendientes)
    paso = request.POST.get('paso', '1')
    metodo = request.POST.get('metodo')
    
    context = {
        'pendientes': rentas_pendientes,
        'total': total,
        'paso': paso,
        'metodo': metodo,
    }

    if request.method == 'POST':
        hoy = timezone.now().date()

        if paso == '2': 
            f_inicio_str = request.POST.get('f_inicio')
            f_fin_str = request.POST.get('f_fin')
            
            if not f_inicio_str or not f_fin_str:
                messages.error(request, "Debes seleccionar ambas fechas.")
                context['paso'] = '1'
            else:
                try:
                    f_inicio = timezone.datetime.strptime(f_inicio_str, '%Y-%m-%d').date()
                    f_fin = timezone.datetime.strptime(f_fin_str, '%Y-%m-%d').date()

                    
                    if f_inicio < hoy:
                        messages.error(request, "La renta debe iniciar hoy o en una fecha futura.")
                        context['paso'] = '1'
                    elif f_fin <= f_inicio:
                        messages.error(request, "La fecha de fin debe ser posterior al inicio.")
                        context['paso'] = '1'
                    elif (f_fin - f_inicio).days > 20:
                        messages.error(request, "El máximo permitido son 20 días de renta.")
                        context['paso'] = '1'
                    else:
                        
                        rentas_pendientes.update(fecha_salida=f_inicio, fecha_regreso=f_fin)
                        context['duracion'] = (f_fin - f_inicio).days
                        context['paso'] = '2' 
                except ValueError:
                    messages.error(request, "Formato de fecha inválido.")
                    context['paso'] = '1'

        
        elif paso == '3':
            if not metodo:
                messages.error(request, "Por favor selecciona un método de pago.")
                context['paso'] = '2'
            else:
                if metodo == 'tienda':
                    rentas_pendientes.update(estado='pago_tienda')
                    messages.success(request, "Reserva lista. Paga en sucursal para activar tu renta.")
                    return redirect('gestion:perfil_cliente')
                
                context['paso'] = '3'

        elif paso == 'final':
            for r in rentas_pendientes:
                r.estado = 'Activa'
                r.save()
              
                r.articulo.estado = 'Rentado'
                r.articulo.save()
                
            messages.success(request, "¡Pago procesado con éxito! Tu renta ya está activa.")
            return redirect('gestion:perfil_cliente')

    return render(request, 'gestion/checkout.html', context)

from django.contrib.auth.decorators import login_required, user_passes_test

def es_admin(user):
    return user.groups.filter(name='administrador').exists() or user.is_superuser

@login_required
def inventario_view(request):
    return render(request, 'staff/inventario.html')

@login_required
def rentas_view(request):
    return render(request, 'staff/rentas.html')

@login_required
def recepcion_view(request):
    return render(request, 'staff/recepcion.html')

@login_required
def configuracion_view(request):
    return render(request, 'staff/configuracion.html')

@login_required
def caja_dashboard_view(request):
    
    from .models import Renta 
    rentas = Renta.objects.all()
    rentas_en_caja = Renta.objects.filter(estado__in=['pendiente', 'activa']).order_by('-id')
    
    return render(request, 'staff/caja_dashboard.html', {'rentas': rentas})


def es_tecnico_o_admin(user):
    return user.groups.filter(name__in=['tecnico', 'administrador']).exists() or user.is_superuser

def es_inventarista(user):
    return user.groups.filter(name__in=['tecnico', 'caja', 'administrador']).exists() or user.is_superuser

def es_admin_puro(user):
    return user.groups.filter(name='administrador').exists() or user.is_superuser



@login_required
@user_passes_test(es_inventarista)
def inventario_view(request):
    articulos = Articulo.objects.all()
    return render(request, 'staff/inventario.html', {'articulos': articulos})

@login_required
@user_passes_test(es_tecnico_o_admin)
def recepcion_view(request):
    
    reportes = Renta.objects.filter(estado='finalizada') 
    return render(request, 'staff/recepcion.html', {'reportes': reportes})

@login_required
@user_passes_test(es_admin_puro)
def sistema_view(request):
    
    articulos_top = Articulo.objects.all().order_by('-precio') 
    clientes = Cliente.objects.all()
    return render(request, 'staff/sistema.html', {
        'articulos': articulos_top,
        'clientes': clientes
    })


@login_required
def procesar_pago_tienda_view(request, renta_id):
    renta = get_object_or_404(Renta, id=renta_id)
    if request.method == 'POST':
        renta.estado = 'activa' 
        renta.save()
        messages.success(request, f"Pago procesado para {renta.articulo.nombre}")
    
    return redirect('gestion:caja_dashboard')

@login_required
def procesar_devolucion_view(request, renta_id):
    renta = get_object_or_404(Renta, id=renta_id)
    
    if request.method == 'POST':
       
        renta.estado = 'finalizada' 
        renta.save()
        
        
        articulo = renta.articulo
        articulo.estado = 'revision' 
        articulo.save()
        
        messages.success(request, f"Entrada registrada: {articulo.nombre} quitado de caja.")
    
    return redirect('gestion:caja_dashboard')

def caja_dashboard_view(request):

    rentas = Renta.objects.all().order_by('-id') 
    return render(request, 'staff/caja_dashboard.html', {'rentas': rentas})

from django.shortcuts import render, redirect, get_object_or_404
from .forms import ArticuloForm
from .models import Articulo

def agregar_articulo_view(request):
    if request.method == 'POST':
        form = ArticuloForm(request.POST)
        if form.is_valid():
            form.save() 
            return redirect('gestion:inventario_view')
    else:
        form = ArticuloForm()
    return render(request, 'staff/articulo_form.html', {'form': form, 'titulo': 'Agregar Nuevo Artículo'})


def editar_articulo_view(request, articulo_id):
    articulo = get_object_or_404(Articulo, id=articulo_id)
    if request.method == 'POST':
        
        form = ArticuloForm(request.POST, instance=articulo)
        if form.is_valid():
            form.save()
            return redirect('gestion:inventario_view')
    else:
        form = ArticuloForm(instance=articulo)
    return render(request, 'staff/articulo_form.html', {'form': form, 'titulo': 'Editar Artículo'})
from django.db import models
from django.contrib.auth.models import User


from django.contrib.auth.decorators import user_passes_test

def es_admin(user):
    return user.is_staff

@user_passes_test(es_admin)
def sistema_dashboard_view(request):
    # Aquí irá la lógica
    pass

from django.db.models import Count

@user_passes_test(es_admin)
def sistema_articulos_view(request):
    criterio = request.GET.get('orden', 'nombre')
    
    
    articulos = Articulo.objects.annotate(total_rentas=Count('renta'))
    
    if criterio == 'precio':
        articulos = articulos.order_by('precio')
    elif criterio == 'popularidad':
        articulos = articulos.order_by('-total_rentas')
        
    return render(request, 'sistema/articulos_lista.html', {'articulos': articulos})

@user_passes_test(es_admin)
def gestionar_cliente_view(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    
    if request.method == 'POST':
        accion = request.POST.get('accion')
        
        if accion == 'cambiar_puntos':
            cliente.puntos = request.POST.get('puntos')
        elif accion == 'banear':
            cliente.esta_baneado = not cliente.esta_baneado
        elif accion == 'multar':
            monto = request.POST.get('monto')
            Multa.objects.create(cliente=cliente, monto=monto, motivo="Artículo roto")
            
        cliente.save()
        return redirect('gestion:perfil_cliente_admin', cliente_id=cliente.id)

    return render(request, 'sistema/perfil_cliente_admin.html', {'cliente': cliente})

    

def es_admin(user):
    return user.is_staff

@user_passes_test(es_admin)
def sistema_articulos_view(request):
    
    orden = request.GET.get('orden', 'nombre')
    
    
    articulos = Articulo.objects.annotate(veces_rentado=Count('renta'))
    
    if orden == 'precio_asc':
        articulos = articulos.order_by('precio')
    elif orden == 'precio_desc':
        articulos = articulos.order_by('-precio')
    elif orden == 'popularidad':
        articulos = articulos.order_by('-veces_rentado')
    else:
        articulos = articulos.order_by('nombre')
        
    return render(request, 'sistema/articulos_lista.html', {'articulos': articulos})

@user_passes_test(es_admin)
def sistema_perfil_cliente_view(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    todos_los_articulos = Articulo.objects.all() 
    
    if request.method == 'POST':
        accion = request.POST.get('accion')
        
        if accion == 'actualizar_puntos':
            cliente.puntos = request.POST.get('puntos')
            cliente.save()
            messages.success(request, "Puntos actualizados correctamente.")
            
        elif accion == 'toggle_ban':
            cliente.esta_baneado = not cliente.esta_baneado
            cliente.save()
            estado = "BANEADO" if cliente.esta_baneado else "DESBANEADO"
            messages.success(request, f"El cliente ahora está {estado}.")
            
        elif accion == 'multar':
            monto = request.POST.get('monto')
            motivo = request.POST.get('motivo')
            articulo_id = request.POST.get('articulo_id')
            articulo_roto = get_object_or_404(Articulo, id=articulo_id)
            
            Multa.objects.create(
                cliente=cliente, 
                articulo=articulo_roto, 
                monto=monto, 
                motivo=motivo
            )
            messages.success(request, "Multa registrada exitosamente.")
            
        return redirect('gestion:sistema_perfil_cliente', cliente_id=cliente.id)
        
    return render(request, 'sistema/perfil_cliente.html', {
        'cliente': cliente,
        'articulos': todos_los_articulos
    })