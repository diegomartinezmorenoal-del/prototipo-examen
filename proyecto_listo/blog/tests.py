import json
from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse

from .forms import IntervencionForm
from .models import Animal, AplicacionMovil, Intervencion, Tratamiento, Usuario, Valoracion

HOY = date.today()
DESC = 'x' * 100


class IntervencionTests(TestCase):
    def setUp(self):
        self.animal = Animal.objects.create(nombre='Rex', fecha_nacimiento=date(2020, 1, 1))
        self.cachorro = Animal.objects.create(nombre='Peque', fecha_nacimiento=HOY - timedelta(days=60))
        self.apto = Tratamiento.objects.create(nombre='A', apto_para_intervenciones=True)
        self.no_apto = Tratamiento.objects.create(nombre='B', apto_para_intervenciones=False)
        self.vet = Usuario.objects.create_user('vet', password='1234', rol=Usuario.CREADOR)

    def datos(self, **kw):
        d = {
            'nombre': 'Op1', 'descripcion': DESC, 'tipo': 'CIR',
            'tratamientos': [self.apto.pk], 'animales': [self.animal.pk], 'nivel_riesgo': 5,
            'fecha_programada': HOY, 'fecha_fin_recuperacion': HOY + timedelta(days=3),
        }
        d.update(kw)
        return d

    def crear(self, **kw):
        self.client.force_login(self.vet)
        return self.client.post(reverse('intervencion_crear'), self.datos(**kw))

    def test_validaciones(self):
        self.assertTrue(IntervencionForm(self.datos()).is_valid())
        self.assertIn('descripcion', IntervencionForm(self.datos(descripcion='x' * 99)).errors)       # 2
        self.assertIn('tratamientos', IntervencionForm(self.datos(tratamientos=[self.no_apto.pk])).errors)  # 3
        self.assertIn('animales', IntervencionForm(self.datos(animales=[self.cachorro.pk])).errors)   # 4
        self.assertIn('nivel_riesgo', IntervencionForm(self.datos(nivel_riesgo=11)).errors)           # 5
        self.assertIn('nivel_riesgo', IntervencionForm(self.datos(nivel_riesgo=-1)).errors)
        self.assertIn('fecha_programada', IntervencionForm(self.datos(fecha_programada=HOY + timedelta(days=3))).errors)  # 6
        self.assertIn('fecha_fin_recuperacion', IntervencionForm(self.datos(fecha_fin_recuperacion=HOY - timedelta(days=1))).errors)  # 7
        self.assertTrue(IntervencionForm(self.datos(fecha_programada=HOY - timedelta(days=1), fecha_fin_recuperacion=HOY)).is_valid())

    def test_nombre_unico_y_veterinario_automatico(self):
        r = self.crear()
        self.assertRedirects(r, reverse('intervencion_listar'))
        i = Intervencion.objects.get()
        self.assertEqual(i.veterinario, self.vet)                    # 8
        self.assertEqual(list(i.animales.all()), [self.animal])      # m2m guardado
        r = self.crear()                                             # mismo nombre
        self.assertEqual(Intervencion.objects.count(), 1)            # 1
        # editar con el mismo nombre es válido
        r = self.client.post(reverse('intervencion_editar', args=[i.pk]), self.datos(nivel_riesgo=7))
        self.assertRedirects(r, reverse('intervencion_listar'))
        i.refresh_from_db(); self.assertEqual(i.nivel_riesgo, 7)

    def test_crear_exige_login(self):
        r = self.client.get(reverse('intervencion_crear'))
        self.assertEqual(r.status_code, 302); self.assertIn('/login/', r.url)

    def test_busqueda_y_eliminar(self):
        self.crear(nombre='Castración', nivel_riesgo=8)
        self.crear(nombre='Vacuna', descripcion='perro ' * 20, nivel_riesgo=2,
                   fecha_programada=HOY - timedelta(days=2))
        b = Intervencion.objects.get(nombre='Vacuna'); b.completada = True; b.save()
        a = Intervencion.objects.get(nombre='Castración')
        url = reverse('intervencion_buscar')
        r = lambda **q: {o.pk for o, _ in self.client.get(url, q).context['filas']}
        self.assertEqual(r(texto='castra'), {a.pk})
        self.assertEqual(r(texto='perro'), {b.pk})
        self.assertEqual(r(riesgo_minimo=5), {a.pk})
        self.assertEqual(r(fecha_desde=HOY.isoformat()), {a.pk})
        self.assertEqual(r(fecha_hasta=(HOY - timedelta(days=1)).isoformat()), {b.pk})
        self.assertEqual(r(animales=[self.animal.pk]), {a.pk, b.pk})
        self.assertEqual(r(no_completadas='on'), {a.pk})
        self.assertEqual(self.client.get(reverse('intervencion_listar')).status_code, 200)
        self.client.post(reverse('intervencion_eliminar', args=[a.pk]))
        self.assertEqual(Intervencion.objects.count(), 1)


class AuthTests(TestCase):
    def test_registro_login_logout_y_header(self):
        r = self.client.post(reverse('registro'), {
            'username': 'ana', 'email': 'a@a.com', 'rol': Usuario.CLIENTE,
            'password1': 'Clave-muy-Segura-91', 'password2': 'Clave-muy-Segura-91'})
        self.assertRedirects(r, reverse('inicio'))
        u = Usuario.objects.get(username='ana'); self.assertEqual(u.rol, Usuario.CLIENTE)
        self.assertContains(self.client.get(reverse('inicio')), 'ana (Cliente)')
        self.client.post(reverse('logout'))
        self.assertNotContains(self.client.get(reverse('inicio')), 'ana (Cliente)')
        r = self.client.post(reverse('login'), {'username': 'ana', 'password': 'Clave-muy-Segura-91'})
        self.assertRedirects(r, reverse('inicio'))


class ValoracionTests(TestCase):
    def setUp(self):
        self.app = AplicacionMovil.objects.create(nombre='App', fechaCreacion=HOY - timedelta(days=30))
        self.user = Usuario.objects.create_user('ana', password='1234')

    def datos(self, **kw):
        d = {'comentario': 'Muy buena', 'aplicacion': self.app.pk, 'usuario': self.user.pk,
             'puntuacion': 4, 'fecha': (HOY - timedelta(days=1)).isoformat()}
        d.update(kw); return d

    def j(self, method, url, data=None):
        return getattr(self.client, method)(url, json.dumps(data or {}), content_type='application/json')

    def test_api_crud(self):
        r = self.j('post', reverse('valoracion_api_lista'), self.datos())
        self.assertEqual(r.status_code, 201)
        pk = r.json()['id']
        url = reverse('valoracion_api_detalle', args=[pk])
        self.assertEqual(self.client.get(url).json()['puntuacion'], 4)
        self.assertEqual(self.j('put', url, self.datos(puntuacion=2)).json()['puntuacion'], 2)
        r = self.j('patch', url, {'comentario': 'Cambiado'})
        self.assertEqual(r.json()['comentario'], 'Cambiado'); self.assertEqual(r.json()['puntuacion'], 2)
        self.assertEqual(self.client.get(reverse('valoracion_api_lista'), {'texto': 'cambi'}).json()['resultados'][0]['id'], pk)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(Valoracion.objects.count(), 0)

    def test_fecha_validaciones(self):
        for f in (HOY + timedelta(days=1), HOY - timedelta(days=30), HOY - timedelta(days=40)):
            self.assertEqual(self.j('post', reverse('valoracion_api_lista'), self.datos(fecha=f.isoformat())).status_code, 400, f)
        self.assertEqual(self.j('post', reverse('valoracion_api_lista'), self.datos(fecha=HOY.isoformat())).status_code, 201)

    def test_html_y_aplicacion(self):
        self.client.post(reverse('valoracion_crear'), self.datos())
        v = Valoracion.objects.get()
        r = self.client.get(reverse('valoracion_buscar'), {'texto': 'buena', 'aplicacion': self.app.pk, 'usuario': self.user.pk})
        self.assertEqual([o for o, _ in r.context['filas']], [v])
        self.client.post(reverse('valoracion_editar', args=[v.pk]), self.datos(puntuacion=1))
        v.refresh_from_db(); self.assertEqual(v.puntuacion, 1)
        self.client.post(reverse('valoracion_eliminar', args=[v.pk]))
        self.assertEqual(Valoracion.objects.count(), 0)
        # CRUD de AplicacionMovil (sin form de búsqueda)
        self.client.post(reverse('aplicacion_crear'), {'nombre': 'Nueva', 'fechaCreacion': HOY.isoformat()})
        self.assertEqual(self.client.get(reverse('aplicacion_listar')).status_code, 200)
        self.assertEqual(AplicacionMovil.objects.filter(nombre='Nueva').count(), 1)
