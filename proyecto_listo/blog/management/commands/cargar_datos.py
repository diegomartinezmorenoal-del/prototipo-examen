from datetime import date, timedelta

from django.core.management.base import BaseCommand

from blog.models import Animal, AplicacionMovil, Tratamiento, Usuario


class Command(BaseCommand):
    help = 'Carga datos de ejemplo y 3 usuarios (admin/creador/cliente, contraseña 1234)'

    def handle(self, *args, **options):
        for n, e, f in [('Rex', 'Perro', date(2020, 3, 1)), ('Misi', 'Gato', date(2019, 6, 15)),
                        ('Cachorro', 'Perro', date.today() - timedelta(days=60))]:
            Animal.objects.get_or_create(nombre=n, defaults={'especie': e, 'fecha_nacimiento': f})
        for n, apto in [('Anestesia', True), ('Vendaje', True), ('Masaje', False)]:
            Tratamiento.objects.get_or_create(nombre=n, defaults={'apto_para_intervenciones': apto})
        for n in ['FitApp', 'ChatPlus']:
            AplicacionMovil.objects.get_or_create(
                nombre=n, defaults={'fechaCreacion': date.today() - timedelta(days=200)})
        for u, rol in [('admin1', Usuario.ADMINISTRADOR), ('creador1', Usuario.CREADOR),
                       ('cliente1', Usuario.CLIENTE)]:
            if not Usuario.objects.filter(username=u).exists():
                Usuario.objects.create_user(u, password='1234', rol=rol)
        self.stdout.write(self.style.SUCCESS('Datos cargados'))
