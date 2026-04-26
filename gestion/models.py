from django.db import models
from django.contrib.auth.models import User

class Empleado(models.Model):
    ROLES = (('Caja', 'Cajero'), ('Tecnico', 'Técnico'), ('Admin', 'Administrador'))
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    rol = models.CharField(max_length=20, choices=ROLES)
    def __str__(self): return f"{self.usuario.username} ({self.rol})"

class Cliente(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    puntos = models.IntegerField(default=0)
    esta_baneado = models.BooleanField(default=False)
    def __str__(self): return self.usuario.username

class Articulo(models.Model):
    ESTADOS = (('Disponible', 'Disponible'), ('Rentado', 'Rentado'), ('Reparacion', 'En reparación'))
    TIPOS = (('Consola', 'Consola'), ('Juego', 'Videojuego'), ('Pelicula', 'Película'))
    marca = models.CharField(max_length=100, blank=True, null=True)
    ano = models.IntegerField(default=1990)
    nombre = models.CharField(max_length=200)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='Disponible')
    precio = models.DecimalField(max_digits=6, decimal_places=2)
    imagen_url = models.URLField(max_length=500, blank=True, null=True)
    def __str__(self): return self.nombre

class Renta(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    articulo = models.ForeignKey(Articulo, on_delete=models.CASCADE)
    fecha_salida = models.DateTimeField(auto_now_add=True)
    fecha_regreso = models.DateTimeField(null=True, blank=True)
    
    estado = models.CharField(max_length=50, default='Activa') 

    def __str__(self):
        return f"{self.articulo.nombre} - {self.cliente.usuario.username}"

class MensajeStaff(models.Model):
    remitente = models.ForeignKey(Empleado, on_delete=models.CASCADE)
    texto = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

class Multa(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    articulo = models.ForeignKey(Articulo, on_delete=models.CASCADE)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    motivo = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Multa a {self.cliente.usuario.username} por ${self.monto}"