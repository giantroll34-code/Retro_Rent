from django.urls import path
from . import views

app_name = 'gestion'

urlpatterns = [
   
    path('', views.inicio, name='inicio'),
    path('login-cliente/', views.login_cliente_view, name='login_cliente'),
    path('login-empleado/', views.login_empleados_view, name='login_empleado'),
    path('logout/', views.cerrar_sesion, name='logout'),
    path('catalogo/', views.catalogo, name='catalogo'),
    path('perfil/', views.perfil_cliente, name='perfil_cliente'),
    path('renta/confirmar/<int:articulo_id>/', views.rentar_articulo, name='rentar_articulo'),
    path('mochila/pagar/', views.checkout_renta, name='checkout_renta'),
    path('pago-online/', views.pago_online, name='pago_online'),
    path('procesar-pago-online/', views.procesar_pago_online, name='procesar_pago_online'),
    path('staff/dashboard/', views.dashboard_empleado, name='dashboard_empleado'),
    path('staff/chat/', views.chat_staff, name='chat_staff'),
    path('staff/caja/', views.caja_dashboard_view, name='caja_dashboard'),
    path('staff/inventario/', views.inventario_view, name='inventario'),
    path('staff/recepcion/', views.recepcion_view, name='recepcion'),
    path('staff/caja/cobrar/<int:renta_id>/', views.procesar_pago_tienda_view, name='procesar_pago_tienda'),
    path('staff/caja/devolucion/<int:renta_id>/', views.procesar_devolucion_view, name='procesar_devolucion'),
    path('staff/sistema/', views.sistema_view, name='sistema'),
    path('staff/caja/pagar/<int:renta_id>/', views.caja_procesar_pago, name='caja_procesar_pago'),
    path('staff/caja/devolver/<int:renta_id>/', views.caja_recibir_articulo, name='caja_recibir_articulo'),
    path('staff/admin/', views.panel_admin, name='panel_admin'),
    path('staff/admin/bloquear/<int:cliente_id>/', views.admin_bloquear_cliente, name='admin_bloquear_cliente'),
    path('staff/admin/puntos/<int:cliente_id>/', views.actualizar_puntos, name='actualizar_puntos'),
    path('staff/tecnico/', views.dashboard_tecnico, name='dashboard_tecnico'),
    path('staff/tecnico/estado/<int:articulo_id>/', views.cambiar_estado_tecnico, name='cambiar_estado_tecnico'),
    path('mochila/pagar/', views.checkout_renta, name='checkout_renta'),
    path('staff/login/', views.login_empleados_view, name='login_empleados'),
    path('staff/rentas/', views.rentas_view, name='rentas_activas'),
    path('staff/configuracion/', views.configuracion_view, name='configuracion'),
    path('devolucion/<int:renta_id>/', views.procesar_devolucion_view, name='procesar_devolucion'),
    path('staff/inventario/nuevo/', views.agregar_articulo_view, name='agregar_articulo'),
    path('staff/inventario/editar/<int:articulo_id>/', views.editar_articulo_view, name='editar_articulo'),
    
]
