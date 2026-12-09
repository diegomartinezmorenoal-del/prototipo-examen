# =====================================================================
# forms.py   <- AQUÍ ES DONDE MÁS TRABAJAS MAÑANA
#
# LEYENDA:  ✅ NO TOCAR   ✏️ CAMBIAR/BORRAR MAÑANA   📋 PLANTILLA para copiar
#
# MAÑANA, por cada modelo:
#   A) Un  ModeloForm  (ModelForm)  -> crear y editar, con las VALIDACIONES.
#   B) (si piden búsqueda) un  BusquedaForm  (Form) con el método  filtrar(self, queryset).
# Luego los importas en urls.py y los pasas a crud(...).
#
# DÓNDE VA CADA VALIDACIÓN:
#   - un solo campo           -> def clean_<nombre_del_campo>(self)   (el nombre EXACTO del campo)
#   - varios campos a la vez  -> def clean(self)  con self.add_error('campo', 'mensaje')
#   - restringir opciones     -> queryset=Modelo.objects.filter(...) en el campo del select
# =====================================================================
import calendar
from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q

# ✏️ CAMBIAR: importa tus modelos (deja Usuario)
from .models import (
    Animal, AplicacionMovil, Intervencion, Tratamiento, Usuario, Valoracion,
)


# ✅ NO TOCAR: selector de fecha del navegador. Uso:  widgets = {'fecha': FechaInput()}
class FechaInput(forms.DateInput):
    input_type = 'date'

    def __init__(self, **kwargs):
        kwargs.setdefault('format', '%Y-%m-%d')
        super().__init__(**kwargs)


# ✅ NO TOCAR: fecha de hace N meses.  restar_meses(date.today(), 6)
# Para años: restar_meses(date.today(), 12 * 18)  -> hace 18 años.
def restar_meses(fecha, meses):
    total = fecha.year * 12 + (fecha.month - 1) - meses
    anio, mes = divmod(total, 12)
    mes += 1
    dia = min(fecha.day, calendar.monthrange(anio, mes)[1])
    return date(anio, mes, dia)


# ✅ NO TOCAR: formulario de registro (usuario + email + rol + contraseñas)
class RegistroForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Usuario
        fields = ['username', 'email', 'rol']


# =====================================================================
# 📋 PLANTILLA DE ModelForm (copiar, pegar y cambiar nombres)
#
# class MiModeloForm(forms.ModelForm):
#
#     # --- Select con opciones RESTRINGIDAS (ej. solo tratamientos aptos) ---
#     muchos = forms.ModelMultipleChoiceField(                 # N a N  (varios)
#         queryset=OtroModelo.objects.filter(apto=True))       # <- el filtro
#     uno = forms.ModelChoiceField(queryset=OtroModelo.objects.all())   # N a 1 (uno)
#
#     class Meta:
#         model = MiModelo                                     # <- tu modelo
#         fields = ['campo1', 'campo2', 'fecha']               # <- los campos del form
#                                                              #    (NO pongas el que se asigna solo, ej. veterinario)
#         widgets = {
#             'fecha': FechaInput(),                           # selector de fecha
#             'descripcion': forms.Textarea(attrs={'rows': 5}),
#         }
#
#     # --- ÚNICO (no pueden existir dos iguales) ---
#     def clean_nombre(self):
#         valor = self.cleaned_data['nombre'].strip()
#         existentes = MiModelo.objects.filter(nombre__iexact=valor)
#         if self.instance.pk:                                 # al EDITAR, excluir el propio
#             existentes = existentes.exclude(pk=self.instance.pk)
#         if existentes.exists():
#             raise forms.ValidationError('Ya existe uno con ese nombre.')
#         return valor
#
#     # --- MÍNIMO N CARACTERES ---
#     def clean_descripcion(self):
#         valor = self.cleaned_data['descripcion'].strip()
#         if len(valor) < 100:
#             raise forms.ValidationError('Mínimo 100 caracteres.')
#         return valor
#
#     # --- RANGO NUMÉRICO (0 a 10) ---
#     def clean_nivel(self):
#         valor = self.cleaned_data['nivel']
#         if valor < 0 or valor > 10:
#             raise forms.ValidationError('Debe estar entre 0 y 10.')
#         return valor
#
#     # --- FECHA igual o posterior a HOY  (si piden "posterior": usar <= ; "anterior": >) ---
#     def clean_fecha_fin(self):
#         valor = self.cleaned_data['fecha_fin']
#         if valor < date.today():
#             raise forms.ValidationError('Debe ser hoy o posterior.')
#         return valor
#
#     # --- EDAD MÍNIMA de los objetos elegidos (ej. animales con >= 6 meses) ---
#     def clean_animales(self):
#         elegidos = self.cleaned_data['animales']
#         limite = restar_meses(date.today(), 6)
#         malos = [a.nombre for a in elegidos if a.fecha_nacimiento > limite]
#         if malos:
#             raise forms.ValidationError('Menores de 6 meses: ' + ', '.join(malos))
#         return elegidos
#
#     # --- ENTRE VARIOS CAMPOS (fecha_a < fecha_b) y/o contra un objeto relacionado ---
#     def clean(self):
#         cleaned = super().clean()
#         a, b = cleaned.get('fecha_a'), cleaned.get('fecha_b')
#         if a and b and a >= b:
#             self.add_error('fecha_a', 'Debe ser anterior a la fecha b.')
#         # contra un campo del objeto elegido:
#         # app, fecha = cleaned.get('aplicacion'), cleaned.get('fecha')
#         # if app and fecha and fecha <= app.fechaCreacion:
#         #     self.add_error('fecha', 'Debe ser posterior a la creación de la app.')
#         return cleaned
#
# 📋 PLANTILLA DE BÚSQUEDA (Form normal + método filtrar). Deja SOLO los filtros que pidan.
#
# class MiModeloBusquedaForm(forms.Form):
#     texto = forms.CharField(required=False, label='Texto')                       # contiene
#     desde = forms.DateField(required=False, widget=FechaInput(), label='Desde')  # fecha >=
#     hasta = forms.DateField(required=False, widget=FechaInput(), label='Hasta')  # fecha <=
#     minimo = forms.IntegerField(required=False, label='Mayor que')               # número >
#     uno = forms.ModelChoiceField(queryset=OtroModelo.objects.all(), required=False)
#     muchos = forms.ModelMultipleChoiceField(queryset=OtroModelo.objects.all(), required=False)
#     solo_pendientes = forms.BooleanField(required=False, label='No completadas')  # checkbox
#
#     def filtrar(self, queryset):                 # <- crud() llama a este método
#         d = self.cleaned_data
#         if d.get('texto'):                       # texto en nombre O descripción
#             queryset = queryset.filter(Q(nombre__icontains=d['texto']) |
#                                        Q(descripcion__icontains=d['texto']))
#         if d.get('desde'):
#             queryset = queryset.filter(fecha__gte=d['desde'])
#         if d.get('hasta'):
#             queryset = queryset.filter(fecha__lte=d['hasta'])
#         if d.get('minimo') is not None:
#             queryset = queryset.filter(numero__gt=d['minimo'])     # gt = mayor; gte = mayor o igual
#         if d.get('uno'):
#             queryset = queryset.filter(otro=d['uno'])
#         if d.get('muchos'):
#             queryset = queryset.filter(muchos__in=d['muchos'])
#         if d.get('solo_pendientes'):
#             queryset = queryset.filter(completada=False)
#         return queryset.distinct()               # distinct() SIEMPRE (evita duplicados con N a N)
# =====================================================================


# =====================================================================
# ✏️ EJEMPLO (foto del profesor): BORRAR TODO LO DE ABAJO MAÑANA y sustituir.
# Las validaciones van numeradas igual que en la foto.
# =====================================================================
class IntervencionForm(forms.ModelForm):

    # 3. Tratamiento apto: solo los que tienen apto_para_intervenciones=True
    tratamientos = forms.ModelMultipleChoiceField(
        queryset=Tratamiento.objects.filter(apto_para_intervenciones=True),
    )
    animales = forms.ModelMultipleChoiceField(queryset=Animal.objects.all())

    class Meta:
        model = Intervencion
        # 8. 'veterinario' NO está aquí: se asigna solo con el usuario logueado
        fields = [
            'nombre', 'descripcion', 'tipo', 'tratamientos', 'animales',
            'nivel_riesgo', 'fecha_programada', 'fecha_fin_recuperacion', 'completada',
        ]
        widgets = {
            'fecha_programada': FechaInput(),
            'fecha_fin_recuperacion': FechaInput(),
            'descripcion': forms.Textarea(attrs={'rows': 5}),
        }

    # 1. Nombre único
    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()
        existentes = Intervencion.objects.filter(nombre__iexact=nombre)
        if self.instance.pk:
            existentes = existentes.exclude(pk=self.instance.pk)
        if existentes.exists():
            raise forms.ValidationError('Ya existe una intervención con ese nombre.')
        return nombre

    # 2. Descripción: mínimo 100 caracteres
    def clean_descripcion(self):
        descripcion = self.cleaned_data['descripcion'].strip()
        if len(descripcion) < 100:
            raise forms.ValidationError(
                f'La descripción debe tener al menos 100 caracteres (tiene {len(descripcion)}).'
            )
        return descripcion

    # 4. Edad del animal: al menos 6 meses
    def clean_animales(self):
        animales = self.cleaned_data['animales']
        limite = restar_meses(date.today(), 6)
        jovenes = [a.nombre for a in animales if a.fecha_nacimiento > limite]
        if jovenes:
            raise forms.ValidationError(
                'Estos animales tienen menos de 6 meses: ' + ', '.join(jovenes)
            )
        return animales

    # 5. Nivel de riesgo: entre 0 y 10
    def clean_nivel_riesgo(self):
        nivel = self.cleaned_data['nivel_riesgo']
        if nivel < 0 or nivel > 10:
            raise forms.ValidationError('El nivel de riesgo debe estar entre 0 y 10.')
        return nivel

    # 7. Fecha de recuperación: igual o posterior a hoy
    def clean_fecha_fin_recuperacion(self):
        fecha = self.cleaned_data['fecha_fin_recuperacion']
        if fecha < date.today():
            raise forms.ValidationError(
                'La fecha de recuperación debe ser igual o posterior a la fecha actual.'
            )
        return fecha

    # 6. Fechas: fecha_programada < fecha_fin_recuperacion
    def clean(self):
        cleaned = super().clean()
        programada = cleaned.get('fecha_programada')
        fin = cleaned.get('fecha_fin_recuperacion')
        if programada and fin and programada >= fin:
            self.add_error(
                'fecha_programada',
                'La fecha programada debe ser anterior a la fecha de fin de recuperación.',
            )
        return cleaned


class IntervencionBusquedaForm(forms.Form):
    texto = forms.CharField(required=False, label='Texto (nombre o descripción)')
    fecha_desde = forms.DateField(required=False, widget=FechaInput(), label='Programada desde')
    fecha_hasta = forms.DateField(required=False, widget=FechaInput(), label='Programada hasta')
    riesgo_minimo = forms.IntegerField(
        required=False, min_value=0, max_value=10, label='Nivel de riesgo mayor que'
    )
    animales = forms.ModelMultipleChoiceField(
        queryset=Animal.objects.all(), required=False, label='Animales'
    )
    no_completadas = forms.BooleanField(required=False, label='Solo no completadas')

    # Validación del propio formulario de búsqueda: desde <= hasta
    def clean(self):
        cleaned = super().clean()
        desde, hasta = cleaned.get('fecha_desde'), cleaned.get('fecha_hasta')
        if desde and hasta and desde > hasta:
            raise forms.ValidationError('La fecha "desde" no puede ser posterior a "hasta".')
        return cleaned

    # crud() llama a este método con todos los objetos y devuelve los filtrados
    def filtrar(self, queryset):
        d = self.cleaned_data
        if d.get('texto'):
            queryset = queryset.filter(
                Q(nombre__icontains=d['texto']) | Q(descripcion__icontains=d['texto'])
            )
        if d.get('fecha_desde'):
            queryset = queryset.filter(fecha_programada__gte=d['fecha_desde'])
        if d.get('fecha_hasta'):
            queryset = queryset.filter(fecha_programada__lte=d['fecha_hasta'])
        if d.get('riesgo_minimo') is not None:
            queryset = queryset.filter(nivel_riesgo__gt=d['riesgo_minimo'])
        if d.get('animales'):
            queryset = queryset.filter(animales__in=d['animales'])
        if d.get('no_completadas'):
            queryset = queryset.filter(completada=False)
        return queryset.distinct()


class AplicacionMovilForm(forms.ModelForm):
    class Meta:
        model = AplicacionMovil
        fields = ['nombre', 'fechaCreacion']
        widgets = {'fechaCreacion': FechaInput()}


class ValoracionForm(forms.ModelForm):

    class Meta:
        model = Valoracion
        fields = ['comentario', 'aplicacion', 'usuario', 'puntuacion', 'fecha']
        widgets = {
            'fecha': FechaInput(),
            'comentario': forms.Textarea(attrs={'rows': 4}),
        }

    # Fecha: posterior a la creación de la app y <= hoy  (validación entre campos + objeto relacionado)
    def clean(self):
        cleaned = super().clean()
        fecha = cleaned.get('fecha')
        app = cleaned.get('aplicacion')
        if fecha:
            if fecha > date.today():
                self.add_error('fecha', 'La fecha no puede ser posterior a la fecha actual.')
            elif app and fecha <= app.fechaCreacion:
                self.add_error(
                    'fecha',
                    f'La fecha debe ser posterior a la creación de la aplicación ({app.fechaCreacion}).',
                )
        return cleaned


class ValoracionBusquedaForm(forms.Form):
    texto = forms.CharField(required=False, label='Texto en el comentario')
    fecha_desde = forms.DateField(required=False, widget=FechaInput(), label='Desde')
    fecha_hasta = forms.DateField(required=False, widget=FechaInput(), label='Hasta')
    aplicacion = forms.ModelChoiceField(
        queryset=AplicacionMovil.objects.all(), required=False, label='Aplicación'
    )
    usuario = forms.ModelChoiceField(
        queryset=Usuario.objects.all(), required=False, label='Usuario'
    )
    puntuacion_minima = forms.IntegerField(required=False, label='Puntuación mínima')

    def clean(self):
        cleaned = super().clean()
        desde, hasta = cleaned.get('fecha_desde'), cleaned.get('fecha_hasta')
        if desde and hasta and desde > hasta:
            raise forms.ValidationError('La fecha "desde" no puede ser posterior a "hasta".')
        return cleaned

    def filtrar(self, queryset):
        d = self.cleaned_data
        if d.get('texto'):
            queryset = queryset.filter(comentario__icontains=d['texto'])
        if d.get('fecha_desde'):
            queryset = queryset.filter(fecha__gte=d['fecha_desde'])
        if d.get('fecha_hasta'):
            queryset = queryset.filter(fecha__lte=d['fecha_hasta'])
        if d.get('aplicacion'):
            queryset = queryset.filter(aplicacion=d['aplicacion'])
        if d.get('usuario'):
            queryset = queryset.filter(usuario=d['usuario'])
        if d.get('puntuacion_minima') is not None:
            queryset = queryset.filter(puntuacion__gte=d['puntuacion_minima'])
        return queryset
