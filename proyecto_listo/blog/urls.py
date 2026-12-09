# =====================================================================
# urls.py
#
# ✅ NO TOCAR: la lista urlpatterns de arriba (inicio, registro, login, logout).
# ✏️ MAÑANA:
#    1. Cambia los imports por TUS modelos y TUS formularios.
#    2. Borra los crud(...) de ejemplo y deja UNA llamada por modelo.
#
# Cada crud(...) crea solo estas rutas y vistas (con nombre = 'libro'):
#    libro_listar, libro_crear, libro_editar, libro_eliminar, libro_buscar,
#    libro_api_lista, libro_api_detalle
# Y en el header aparece solo el menú de ese modelo.
# =====================================================================
from django.urls import path

from . import views
from .crud import crud

# ✏️ CAMBIAR: tus formularios (los defines en forms.py)
from .forms import (
    AplicacionMovilForm, IntervencionBusquedaForm, IntervencionForm,
    ValoracionBusquedaForm, ValoracionForm,
)
# ✏️ CAMBIAR: tus modelos (deja Usuario si usas roles)
from .models import AplicacionMovil, Intervencion, Usuario, Valoracion

# ✅ NO TOCAR
urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('registro/', views.registro, name='registro'),
    path('login/', views.login_vista, name='login'),
    path('logout/', views.logout_vista, name='logout'),
]

# =====================================================================
# 📋 PLANTILLA (copiar y cambiar):
#
# urlpatterns += crud(
#     'libro',                 # nombre en la URL y prefijo de los names  -> /libro/ , libro_listar
#     'Libros',                # título que sale en el menú y en las páginas
#     Libro,                   # el MODELO
#     LibroForm,               # el formulario de crear/editar (ModelForm)
#     LibroBusquedaForm,       # (opcional) formulario de búsqueda; si no piden búsqueda, quítalo
#     asignar_usuario='autor', # (opcional) campo FK al usuario que se rellena solo al crear
#     roles_escritura=[Usuario.ADMINISTRADOR, Usuario.CREADOR],  # (opcional) quién crea/edita/borra
#     api=True,                # (opcional) añade la API REST: GET, POST, PUT, PATCH, DELETE
# )
# =====================================================================

# ✏️ EJEMPLO: borrar y sustituir
urlpatterns += crud('intervencion', 'Intervenciones', Intervencion, IntervencionForm,
                    IntervencionBusquedaForm, asignar_usuario='veterinario')

urlpatterns += crud('aplicacion', 'Aplicaciones', AplicacionMovil, AplicacionMovilForm)

urlpatterns += crud('valoracion', 'Valoraciones', Valoracion, ValoracionForm,
                    ValoracionBusquedaForm, api=True)
