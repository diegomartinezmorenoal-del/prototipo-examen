# =====================================================================
# admin.py  ->  sirve para meter datos de prueba en http://127.0.0.1:8000/admin/
# (hay que crear antes un superusuario:  python manage.py createsuperuser)
#
# ✅ NO TOCAR: el registro de Usuario (con su campo rol).
# ✏️ MAÑANA: registra tus modelos nuevos con  admin.site.register(MiModelo)
#            y cambia el import de arriba por tus modelos. Borra los de ejemplo.
# =====================================================================
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

# ✏️ CAMBIAR: importa tus modelos (deja Usuario)
from .models import Animal, AplicacionMovil, Intervencion, Tratamiento, Usuario, Valoracion

# ✅ NO TOCAR
admin.site.register(Usuario, UserAdmin)
UserAdmin.fieldsets += (('Rol', {'fields': ('rol',)}),)

# ✏️ CAMBIAR: una línea por modelo
admin.site.register(Animal)
admin.site.register(Tratamiento)
admin.site.register(Intervencion)
admin.site.register(AplicacionMovil)
admin.site.register(Valoracion)
