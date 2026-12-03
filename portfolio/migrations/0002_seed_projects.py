from django.db import migrations


PROJECTS = (
    {
        'title': 'Prime Video Call Center',
        'description': (
            'Catálogo web de películas y series con registro, gestión administrativa '
            'y acceso SSO hacia un Call Center externo.'
        ),
        'technology': 'Django, MySQL, JavaScript',
        'url': 'https://github.com/danniyyel/PrimeVideoCallCenterAhoraSi',
    },
    {
        'title': 'Banco G&N - Solicitud de Cuenta',
        'description': (
            'Prototipo frontend de solicitud bancaria en cuatro pasos, con validación '
            'de RUT chileno y datos personales, dirección y contacto.'
        ),
        'technology': 'HTML, CSS, JavaScript',
        'url': 'https://github.com/danniyyel/Banco-G-N',
    },
    {
        'title': 'VozColectiva',
        'description': (
            'Proyecto colaborativo para compartir audios de forma anónima y solicitar '
            'apoyo psicológico, con feed protegido y panel de gestión.'
        ),
        'technology': 'Django 5.2, MySQL, Python',
        'url': 'https://github.com/BenevolentSun/VozColectivaAhoraSi',
    },
)


def seed_projects(apps, schema_editor):
    Project = apps.get_model('portfolio', 'Project')
    database = schema_editor.connection.alias
    for project in PROJECTS:
        Project.objects.using(database).get_or_create(
            url=project['url'],
            defaults={
                'title': project['title'],
                'description': project['description'],
                'technology': project['technology'],
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ('portfolio', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_projects, migrations.RunPython.noop),
    ]
