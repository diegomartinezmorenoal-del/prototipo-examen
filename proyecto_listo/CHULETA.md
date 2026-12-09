# CHULETA DJANGO (examen) — esqueleto preparado

## MAÑANA, PASO A PASO (lo que hay que hacer cuando te den los modelos)
El esqueleto ya trae: login/registro/logout con roles, plantilla base (header+footer), plantillas
genéricas (lista, formulario, eliminar, búsqueda) y `blog/crud.py`, que genera listar/crear/editar/
eliminar/buscar/API para CUALQUIER modelo. El header se rellena solo.

1. **`blog/models.py`** → borra los modelos de ejemplo (Animal, Tratamiento, Intervencion, AplicacionMovil,
   Valoracion) y pega los de la profesora. **Deja `Usuario(AbstractUser)` con su `rol`**
   (si ella da su propio modelo de usuario, ver abajo).
2. Terminal (con el venv activado):
   `python manage.py makemigrations` → `python manage.py migrate` → `python manage.py createsuperuser`
   (si falla por migraciones viejas: borrar `db.sqlite3` y los `blog/migrations/0*.py`, repetir).
3. **`blog/admin.py`** → `admin.site.register(MiModelo)` por modelo (para meter datos en /admin).
4. **`blog/forms.py`** → por cada modelo un `ModeloForm` (ModelForm: `model`, `fields`) con sus validaciones
   (recetas abajo, sección 2) y, si piden búsqueda, un `BusquedaForm` con método `filtrar(self, qs)` (sección 3).
   Borra los forms de ejemplo. **Deja `RegistroForm`.**
5. **`blog/urls.py`** → importa tus modelos/forms y deja UNA línea por modelo:
   `urlpatterns += crud('libro', 'Libros', Libro, LibroForm, LibroBusquedaForm)`
   Opciones: `asignar_usuario='campo_fk_usuario'` (se rellena con el usuario logueado al crear),
   `roles_escritura=[Usuario.ADMINISTRADOR]` (solo esos roles crean/editan/borran), `api=True` (GET/POST/PUT/PATCH/DELETE).
6. `python manage.py runserver` y probar cada validación a mano. Revisar `form.errors` si algo no guarda.

**No hace falta tocar:** `views.py`, `crud.py`, `base.html`, `header.html`, `footer.html`, `crud_lista.html`,
`formulario.html`, `eliminar.html`, `inicio.html`, `mysite/settings.py` (ya tiene `AUTH_USER_MODEL`, `LOGIN_URL`
y el context processor del menú).

### Si te piden algo que el esqueleto no trae
- **Otro nombre para el modelo de usuario / otros roles:** `models.py` (`ROLES`), `RegistroForm.Meta.model`,
  `AUTH_USER_MODEL` en settings, y `admin.py`. Si ella da un modelo de usuario propio que NO es AbstractUser, díselo
  a Claude/pregunta; si no pide login, puedes ignorar el login y quitar `asignar_usuario`.
- **Cambiar el aspecto de la lista:** `crud_lista.html` (hoy muestra todos los campos solos). Para mostrar solo
  algunos: `{{ objeto.campo }}` en vez del bucle `for etiqueta, valor in datos`.
- **Permisos por rol más finos:** `@rol_requerido(Usuario.ADMINISTRADOR)` (en `crud.py`) sobre una vista propia.
- **Vista propia (algo que crud() no cubre):** escríbela en `views.py` y añade su `path(...)` en `urls.py`.
  Plantilla que hereda: `{% extends 'blog/base.html' %}{% block content %}...{% endblock %}`.
- **Validación "mayor de X meses/años":** en `forms.py` existe `restar_meses(fecha, n)`; compara con `fecha_nacimiento`.
- **Usuario logueado asignado automáticamente:** ya está (`asignar_usuario=`). A mano:
  `obj = form.save(commit=False); obj.campo = request.user; obj.save(); form.save_m2m()`.

### Probar sin navegador
`python manage.py test` (tests de ejemplo en `blog/tests.py`) · `python manage.py cargar_datos`
(crea datos de ejemplo y usuarios admin1/creador1/cliente1, contraseña 1234; adáptalo o ignóralo).

---
(El resto de la chuleta son las recetas de referencia. El código de `crud.py` es el patrón CRUD/REST comentado.)

Código de referencia ya probado en `blog/` (Intervencion y Valoracion). Mañana: cambiar nombres de modelo/campos y copiar el patrón.

## 0. Orden de trabajo (no te saltes pasos)
1. `models.py` → `python manage.py makemigrations` → `python manage.py migrate`
2. `forms.py` (ModelForm + validaciones) y formulario de búsqueda (Form)
3. `views.py` (listar, crear, editar, eliminar, buscar)
4. `urls.py` (y comprobar `include('blog.urls')` en `mysite/urls.py`)
5. Plantillas: `base.html` (con header/footer) y el resto con `{% extends %}`
6. `admin.py` (registrar modelos, para meter datos rápido en /admin) → `createsuperuser`
7. Probar a mano cada validación. Si cambias un modelo: makemigrations + migrate otra vez.

Comandos: `python manage.py runserver` · `createsuperuser` · `check` · `test`
Si falla un campo nuevo en un modelo con datos: dale `default=` o `null=True`.

## 1. Modelos — tipos de campo
```python
CharField(max_length=100)                 # texto corto
TextField()                               # texto largo
IntegerField(validators=[MinValueValidator(0), MaxValueValidator(10)])
DecimalField(max_digits=6, decimal_places=2)
DateField() / DateTimeField()
BooleanField(default=False)
CharField(max_length=3, choices=TIPOS)    # TIPOS = [('CIR','Cirugía'), ...]  -> get_tipo_display()
ForeignKey(Otro, on_delete=models.CASCADE, related_name='xs')   # N a 1
ManyToManyField(Otro, related_name='xs')                         # N a N
CharField(max_length=100, unique=True)    # único
```
`class Meta: ordering = ['campo']` · `def __str__(self)` siempre.

## 2. Validaciones (en el ModelForm)
Un campo → `clean_<campo>`; varios campos a la vez → `clean()`.
```python
from datetime import date
from django import forms

def clean_nombre(self):                       # ÚNICO (al editar, excluye el propio objeto)
    n = self.cleaned_data['nombre'].strip()
    qs = Modelo.objects.filter(nombre__iexact=n)
    if self.instance.pk: qs = qs.exclude(pk=self.instance.pk)
    if qs.exists(): raise forms.ValidationError('Ya existe.')
    return n

def clean_descripcion(self):                  # MÍNIMO N CARACTERES
    d = self.cleaned_data['descripcion']
    if len(d) < 100: raise forms.ValidationError('Mínimo 100 caracteres.')
    return d

def clean_nivel(self):                        # RANGO
    v = self.cleaned_data['nivel']
    if not 0 <= v <= 10: raise forms.ValidationError('Entre 0 y 10.')
    return v

def clean_fecha_fin(self):                    # >= HOY  (> HOY: usar <=; <= HOY: usar >)
    if self.cleaned_data['fecha_fin'] < date.today():
        raise forms.ValidationError('Debe ser hoy o posterior.')
    return self.cleaned_data['fecha_fin']

def clean(self):                              # ENTRE CAMPOS: fecha_a < fecha_b
    c = super().clean()
    a, b = c.get('fecha_a'), c.get('fecha_b')
    if a and b and a >= b:
        self.add_error('fecha_a', 'Debe ser anterior a la fecha b.')
    return c
```
**Fecha posterior a la de un objeto relacionado** (ej. fecha > app.fecha_creacion): en `clean()`, `app = c.get('aplicacion')` y comparar con `app.fecha_creacion`.

**Limitar opciones de un select** (ej. animales nacidos después de X):
```python
animales = forms.ModelMultipleChoiceField(
    queryset=Animal.objects.filter(fecha_nacimiento__gt=date(2015,1,1)))
```
Selección simple → `ModelChoiceField`; múltiple → `ModelMultipleChoiceField`.

**Selector de fecha HTML:** `widgets = {'fecha': forms.DateInput(attrs={'type':'date'}, format='%Y-%m-%d')}`

## 3. Búsqueda avanzada (Form independiente + filtrar)
```python
class BusquedaForm(forms.Form):
    texto = forms.CharField(required=False)
    desde = forms.DateField(required=False, widget=forms.DateInput(attrs={'type':'date'}))
    hasta = forms.DateField(required=False, widget=forms.DateInput(attrs={'type':'date'}))
    minimo = forms.IntegerField(required=False)
    animales = forms.ModelMultipleChoiceField(queryset=Animal.objects.all(), required=False)
    no_completadas = forms.BooleanField(required=False)

    def filtrar(self, qs):
        d = self.cleaned_data
        if d.get('texto'):
            qs = qs.filter(Q(nombre__icontains=d['texto']) | Q(descripcion__icontains=d['texto']))
        if d.get('desde'):   qs = qs.filter(fecha__gte=d['desde'])
        if d.get('hasta'):   qs = qs.filter(fecha__lte=d['hasta'])
        if d.get('minimo') is not None: qs = qs.filter(nivel__gt=d['minimo'])  # "mayor que"
        if d.get('animales'): qs = qs.filter(animales__in=d['animales'])
        if d.get('no_completadas'): qs = qs.filter(completada=False)
        return qs.distinct()      # distinct() imprescindible con ManyToMany
```
Vista (método **GET**, no POST):
```python
def buscar(request):
    qs = Modelo.objects.all()
    form = BusquedaForm(request.GET or None)
    if request.GET and form.is_valid(): qs = form.filtrar(qs)
    return render(request, 'app/buscar.html', {'form': form, 'objetos': qs})
```
Lookups útiles: `__icontains` `__gt` `__gte` `__lt` `__lte` `__in` `__range=(a,b)` `__year` · `Q(a)|Q(b)` (OR) · `.exclude()`.

## 4. CRUD (vistas)
Es lo que genera `blog/crud.py` — patrón fijo:
- **listar:** `render(request, 'x.html', {'objetos': Modelo.objects.all()})`
- **crear:** si POST → `form = F(request.POST)`; `if form.is_valid(): form.save(); return redirect('listar')`; si no → `F()`
- **editar:** igual con `get_object_or_404` y `instance=objeto`
- **eliminar:** si POST → `objeto.delete()`; si no → plantilla de confirmación

`urls.py`: `path('x/<int:pk>/editar/', views.editar, name='editar')`
Plantilla: `{% url 'editar' objeto.pk %}` · en formularios siempre `{% csrf_token %}`.

## 5. Plantilla base y herencia
`base.html`:
```html
{% include 'app/header.html' %}
<main>{% block content %}{% endblock %}</main>
{% include 'app/footer.html' %}
```
Cada vista: `{% extends 'app/base.html' %}` + `{% block content %} ... {% endblock %}`.
Buscador integrado en la plantilla = un `<form method="GET" action="{% url 'buscar' %}">` dentro de `header.html`.
`{% include %}` también sirve para reutilizar el listado entre "lista" y "buscar" (ver `crud_lista.html`).

## 6. API REST (GET, POST, PUT, PATCH, DELETE) — ver `blog/crud.py` (`api=True`)
- `@csrf_exempt` + `import json` + `JsonResponse`
- Leer: `json.loads(request.body)`
- **POST:** `F(datos)` → `201` / errores `400`
- **PUT:** `F(datos, instance=obj)` (todos los campos)
- **PATCH:** coger valores actuales, `actuales.update(datos)`, validar con `F(actuales, instance=obj)`
- **DELETE:** `obj.delete()` → `204`
- Probar con: `curl -X PATCH localhost:8000/api/valoraciones/1/ -H 'Content-Type: application/json' -d '{"puntuacion":3}'`

## 7. Restricciones por usuario/rol (si las piden mañana)
```python
from django.contrib.auth.decorators import login_required
@login_required
def listar(request):
    qs = Intervencion.objects.filter(veterinario=request.user)      # solo las suyas
def editar(request, pk):
    obj = get_object_or_404(Intervencion, pk=pk, veterinario=request.user)   # 404 si no es suyo
```
Requiere `ForeignKey(User, ...)` en el modelo y `form.save(commit=False)` → `obj.veterinario = request.user` → `obj.save()` → (si hay M2M) `form.save_m2m()`.

## 8. Errores típicos
- `NoReverseMatch` → nombre de url mal escrito o falta argumento `pk`.
- `TemplateDoesNotExist` → ruta `app/templates/app/x.html` y app en `INSTALLED_APPS`.
- Formulario no guarda → falta `{% csrf_token %}` o `method="POST"`; mira `form.errors`.
- `no such table` → falta `makemigrations` / `migrate`.
- Búsqueda duplica filas → falta `.distinct()` con ManyToMany.
- Validación de campo no salta → el nombre del método debe ser exactamente `clean_<nombre_del_campo>`.
