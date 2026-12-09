# =====================================================================
# models.py
#
# LEYENDA:  ✅ NO TOCAR   ✏️ CAMBIAR/BORRAR MAÑANA   📋 PLANTILLA para copiar
#
# MAÑANA:
#   1. Deja el bloque "USUARIO" tal cual (login/registro/roles dependen de él).
#   2. BORRA los modelos de ejemplo (todo lo que hay debajo de "EJEMPLO").
#   3. Pega los modelos que te dé la profesora (o crea los tuyos con la plantilla).
#   4. Terminal:  python manage.py makemigrations   y luego   python manage.py migrate
#      (si ya había db.sqlite3 y falla: borra db.sqlite3 y blog/migrations/0*.py y repite)
# =====================================================================
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


# =====================================================================
# ✅ NO TOCAR: USUARIO CON ROLES
# (settings.py ya tiene AUTH_USER_MODEL = 'blog.Usuario')
# ✏️ Solo si piden OTROS roles: cambia la lista ROLES (y los nombres de las constantes).
# =====================================================================
class Usuario(AbstractUser):
    ADMINISTRADOR = 1
    CREADOR = 2
    CLIENTE = 3
    ROLES = [
        (ADMINISTRADOR, 'Administrador'),
        (CREADOR, 'Creador de aplicaciones'),
        (CLIENTE, 'Cliente'),
    ]
    rol = models.PositiveSmallIntegerField(choices=ROLES, default=CLIENTE)

    def __str__(self):
        return self.username


# =====================================================================
# 📋 PLANTILLA DE MODELO (copiar, pegar y cambiar nombres)
#
# class MiModelo(models.Model):
#     nombre = models.CharField(max_length=100)                      # texto corto
#     nombre_unico = models.CharField(max_length=100, unique=True)   # único
#     descripcion = models.TextField()                               # texto largo
#     numero = models.IntegerField()                                 # entero
#     precio = models.DecimalField(max_digits=6, decimal_places=2)   # decimal
#     fecha = models.DateField()                                     # fecha
#     activo = models.BooleanField(default=False)                    # sí/no
#     tipo = models.CharField(max_length=3, choices=[('A', 'Opción A'), ('B', 'Opción B')])  # choice
#     otro = models.ForeignKey(OtroModelo, on_delete=models.CASCADE, related_name='mis')     # N a 1
#     muchos = models.ManyToManyField(OtroModelo, related_name='mis2')                       # N a N
#     usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)        # al usuario
#
#     def __str__(self):          # <- lo que se ve en los select y en las listas
#         return self.nombre
#
# REGLA: un modelo debe estar definido ANTES (más arriba) que el que lo usa en un ForeignKey,
#        o usar su nombre entre comillas: ForeignKey('OtroModelo', ...)
# =====================================================================


# =====================================================================
# ✏️ EJEMPLO (de la foto del profesor): BORRAR TODO LO DE ABAJO MAÑANA
# y sustituir por los modelos reales.
# =====================================================================
class Animal(models.Model):
    nombre = models.CharField(max_length=100)
    especie = models.CharField(max_length=50, blank=True)
    fecha_nacimiento = models.DateField()      # para validar la edad (>= 6 meses)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return f'{self.nombre} ({self.fecha_nacimiento})'


class Tratamiento(models.Model):
    nombre = models.CharField(max_length=100)
    apto_para_intervenciones = models.BooleanField(default=False)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Intervencion(models.Model):
    TIPOS = [
        ('CIR', 'Cirugía'),
        ('VAC', 'Vacunación'),
        ('REV', 'Revisión'),
        ('URG', 'Urgencia'),
    ]

    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField()
    tipo = models.CharField(max_length=3, choices=TIPOS)
    tratamientos = models.ManyToManyField(Tratamiento, related_name='intervenciones')
    animales = models.ManyToManyField(Animal, related_name='intervenciones')
    nivel_riesgo = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )
    fecha_programada = models.DateField()
    fecha_fin_recuperacion = models.DateField()
    completada = models.BooleanField(default=False)
    # Se asigna AUTOMÁTICAMENTE con el usuario logueado (crud(..., asignar_usuario='veterinario')).
    # No está en el formulario.
    veterinario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name='intervenciones_responsable',
    )

    class Meta:
        ordering = ['fecha_programada']
        verbose_name_plural = 'intervenciones'

    def __str__(self):
        return f'{self.nombre} - {self.get_tipo_display()} (riesgo {self.nivel_riesgo})'


# El modelo principal tal como lo da el enunciado
class AplicacionMovil(models.Model):
    nombre = models.CharField(max_length=100)
    fechaCreacion = models.DateField()

    def __str__(self):
        return self.nombre


class Valoracion(models.Model):
    comentario = models.TextField()
    aplicacion = models.ForeignKey(
        AplicacionMovil, on_delete=models.CASCADE, related_name='valoraciones'
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='valoraciones'
    )
    puntuacion = models.IntegerField()
    fecha = models.DateField()

    class Meta:
        ordering = ['-fecha']
        verbose_name_plural = 'valoraciones'

    def __str__(self):
        return f'{self.aplicacion} - {self.usuario} ({self.puntuacion}) {self.fecha}'
