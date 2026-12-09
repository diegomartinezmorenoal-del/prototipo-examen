"""
✅ NO TOCAR (mañana). Aquí no se cambia nada: solo se USA desde urls.py.
   Si quieres entenderlo: cada función de dentro (listar, crear, editar, eliminar, buscar)
   es la vista normal de Django de toda la vida; crud() las crea para el modelo que le pases.

GENERADOR DE CRUD  (para el examen: no hay que escribir views ni plantillas por modelo)

Uso en blog/urls.py, UNA línea por modelo:

    urlpatterns += crud('libro', 'Libros', Libro, LibroForm, LibroBusquedaForm)

Genera (con nombre = 'libro'):
    /libro/                  name='libro_listar'
    /libro/crear/            name='libro_crear'
    /libro/<pk>/editar/      name='libro_editar'
    /libro/<pk>/eliminar/    name='libro_eliminar'
    /libro/buscar/           name='libro_buscar'        (si pasas el form de búsqueda)
    /api/libro/              name='libro_api_lista'     GET lista / POST crear      (si api=True)
    /api/libro/<pk>/         name='libro_api_detalle'   GET / PUT / PATCH / DELETE  (si api=True)

Parámetros opcionales:
    asignar_usuario='veterinario'  -> al CREAR, ese campo (FK a usuario) se rellena solo con
                                      el usuario logueado (y obliga a estar logueado).
    roles_escritura=[Usuario.ADMINISTRADOR]  -> solo esos roles pueden crear/editar/eliminar.
    api=True                       -> añade la API REST (GET, POST, PUT, PATCH, DELETE).

El menú de la cabecera (header.html) se construye solo con cada crud() que registres.
"""
import json
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path
from django.views.decorators.csrf import csrf_exempt

MENU = []  # lo rellena crud(); lo lee el context processor para el header


def menu(request):
    """Context processor: pone 'menu' en todas las plantillas."""
    return {'menu': MENU}


def campos(obj):
    """Lista de (etiqueta, valor) de cualquier objeto, para mostrarlo en la lista."""
    datos = []
    for f in obj._meta.fields:
        if f.name == 'id':
            continue
        valor = getattr(obj, f'get_{f.name}_display')() if f.choices else getattr(obj, f.name)
        datos.append((str(f.verbose_name).capitalize(), valor))
    for m in obj._meta.many_to_many:
        valor = ', '.join(str(x) for x in getattr(obj, m.name).all()) or '-'
        datos.append((str(m.verbose_name).capitalize(), valor))
    return datos


def a_dict(obj):
    """Objeto -> diccionario JSON (FK = id, ManyToMany = lista de ids)."""
    d = {'id': obj.pk}
    for f in obj._meta.fields:
        if f.name != 'id':
            d[f.name] = f.value_from_object(obj)
    for m in obj._meta.many_to_many:
        d[m.name] = [x.pk for x in getattr(obj, m.name).all()]
    return d


def rol_requerido(*roles):
    """Exige login y (si se indican) que request.user.rol esté entre los roles."""
    def decorador(vista):
        @login_required
        @wraps(vista)
        def interna(request, *args, **kwargs):
            if roles and getattr(request.user, 'rol', None) not in roles:
                raise PermissionDenied
            return vista(request, *args, **kwargs)
        return interna
    return decorador


def _json(request):
    try:
        datos = json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return None
    return datos if isinstance(datos, dict) else None


def crud(nombre, titulo, Modelo, Form, Busqueda=None,
         asignar_usuario=None, roles_escritura=None, api=False):

    if asignar_usuario or roles_escritura:
        proteger = rol_requerido(*(roles_escritura or []))
    else:
        def proteger(vista):
            return vista

    MENU.append({'nombre': nombre, 'titulo': titulo, 'buscar': Busqueda is not None, 'api': api})

    def contexto(qs, form=None):
        return {
            'nombre': nombre, 'titulo': titulo, 'form': form,
            'filas': [(o, campos(o)) for o in qs],
        }

    def guardar(form, request, nuevo):
        if asignar_usuario and nuevo:
            obj = form.save(commit=False)
            setattr(obj, asignar_usuario, request.user)   # asignación automática
            obj.save()
            form.save_m2m()                               # imprescindible con ManyToMany
            return obj
        return form.save()

    # ---------- LISTAR ----------
    def listar(request):
        return render(request, 'blog/crud_lista.html', contexto(Modelo.objects.all()))

    # ---------- BUSCAR (GET) ----------
    def buscar(request):
        qs = Modelo.objects.all()
        form = Busqueda(request.GET or None)
        if request.GET:
            qs = Busqueda.filtrar(form, qs) if form.is_valid() else qs.none()
        return render(request, 'blog/crud_lista.html', contexto(qs, form))

    # ---------- CREAR ----------
    @proteger
    def crear(request):
        if request.method == 'POST':
            form = Form(request.POST)
            if form.is_valid():
                guardar(form, request, nuevo=True)
                return redirect(f'{nombre}_listar')
        else:
            form = Form()
        return render(request, 'blog/formulario.html', {
            'form': form, 'titulo': f'Añadir - {titulo}', 'volver': f'{nombre}_listar'})

    # ---------- EDITAR ----------
    @proteger
    def editar(request, pk):
        objeto = get_object_or_404(Modelo, pk=pk)
        if request.method == 'POST':
            form = Form(request.POST, instance=objeto)
            if form.is_valid():
                guardar(form, request, nuevo=False)
                return redirect(f'{nombre}_listar')
        else:
            form = Form(instance=objeto)
        return render(request, 'blog/formulario.html', {
            'form': form, 'titulo': f'Editar - {titulo}', 'volver': f'{nombre}_listar'})

    # ---------- ELIMINAR ----------
    @proteger
    def eliminar(request, pk):
        objeto = get_object_or_404(Modelo, pk=pk)
        if request.method == 'POST':
            objeto.delete()
            return redirect(f'{nombre}_listar')
        return render(request, 'blog/eliminar.html', {
            'objeto': objeto, 'volver': f'{nombre}_listar'})

    rutas = [
        path(f'{nombre}/', listar, name=f'{nombre}_listar'),
        path(f'{nombre}/crear/', crear, name=f'{nombre}_crear'),
        path(f'{nombre}/<int:pk>/editar/', editar, name=f'{nombre}_editar'),
        path(f'{nombre}/<int:pk>/eliminar/', eliminar, name=f'{nombre}_eliminar'),
    ]
    if Busqueda is not None:
        rutas.append(path(f'{nombre}/buscar/', buscar, name=f'{nombre}_buscar'))

    # =================== API REST ===================
    if api:
        @csrf_exempt
        def api_lista(request):
            """GET: lista (acepta filtros de búsqueda) | POST: crear."""
            if request.method == 'GET':
                qs = Modelo.objects.all()
                if Busqueda is not None:
                    form = Busqueda(request.GET)
                    if not form.is_valid():
                        return JsonResponse({'errores': form.errors}, status=400)
                    qs = form.filtrar(qs)
                return JsonResponse({'resultados': [a_dict(o) for o in qs]})
            if request.method == 'POST':
                if asignar_usuario and not request.user.is_authenticated:
                    return JsonResponse({'error': 'Requiere login'}, status=401)
                datos = _json(request)
                if datos is None:
                    return JsonResponse({'error': 'JSON no válido'}, status=400)
                form = Form(datos)
                if form.is_valid():
                    return JsonResponse(a_dict(guardar(form, request, nuevo=True)), status=201)
                return JsonResponse({'errores': form.errors}, status=400)
            return JsonResponse({'error': 'Método no permitido'}, status=405)

        @csrf_exempt
        def api_detalle(request, pk):
            """GET: consultar | PUT: completo | PATCH: parcial | DELETE: eliminar."""
            objeto = get_object_or_404(Modelo, pk=pk)
            if request.method == 'GET':
                return JsonResponse(a_dict(objeto))
            if request.method in ('PUT', 'PATCH'):
                datos = _json(request)
                if datos is None:
                    return JsonResponse({'error': 'JSON no válido'}, status=400)
                if request.method == 'PATCH':          # parcial: valores actuales + lo enviado
                    actuales = a_dict(objeto)
                    actuales.pop('id')
                    actuales.update(datos)
                    datos = actuales
                form = Form(datos, instance=objeto)
                if form.is_valid():
                    return JsonResponse(a_dict(form.save()))
                return JsonResponse({'errores': form.errors}, status=400)
            if request.method == 'DELETE':
                objeto.delete()
                return JsonResponse({}, status=204)
            return JsonResponse({'error': 'Método no permitido'}, status=405)

        rutas += [
            path(f'api/{nombre}/', api_lista, name=f'{nombre}_api_lista'),
            path(f'api/{nombre}/<int:pk>/', api_detalle, name=f'{nombre}_api_detalle'),
        ]

    return rutas
