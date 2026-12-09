"""
✅ NO TOCAR (mañana). Solo si piden una vista propia, añádela aquí y su path() en urls.py.

Vistas generales: inicio + registro / login / logout.
El CRUD de cada modelo NO está aquí: lo genera crud() en blog/crud.py (ver urls.py).
"""
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import RegistroForm


def inicio(request):
    return render(request, 'blog/inicio.html')


def registro(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)          # abre la sesión (cookie de sesión)
            return redirect('inicio')
    else:
        form = RegistroForm()
    return render(request, 'blog/formulario.html', {
        'form': form, 'titulo': 'Registro', 'volver': 'inicio', 'boton': 'Registrarse'})


def login_vista(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            siguiente = request.GET.get('next')
            if siguiente and url_has_allowed_host_and_scheme(siguiente, {request.get_host()}):
                return redirect(siguiente)
            return redirect('inicio')
    else:
        form = AuthenticationForm()
    return render(request, 'blog/formulario.html', {
        'form': form, 'titulo': 'Iniciar sesión', 'volver': 'inicio', 'boton': 'Entrar'})


@require_POST
def logout_vista(request):
    logout(request)
    return redirect('login')
