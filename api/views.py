import logging
from collections import Counter

import requests
from django.http import HttpResponse
from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from guardian.shortcuts import assign_perm
from portfolio.models import Project
from blog.models import Post
from .serializers import ProjectSerializer, PostSerializer
from .permissions import IsGuardianObjectOwnerOrReadOnly
from .services import consultar_google_maps_ubicacion

logger = logging.getLogger(__name__)

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all().order_by('-created_at')
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsGuardianObjectOwnerOrReadOnly]

    def perform_create(self, serializer):
        project = serializer.save(owner=self.request.user)
        # Asignar permisos granulares a nivel de objeto con Django Guardian
        assign_perm('portfolio.change_project', self.request.user, project)
        assign_perm('portfolio.delete_project', self.request.user, project)

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by('-date')
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class GoogleMapsLocationView(APIView):
    """
    Endpoint de integración externa con Google Maps.
    GET /api/external/ubicacion/?q=Santiago,Chile
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        query = request.query_params.get('q', 'Santiago, Chile')
        try:
            resultado = consultar_google_maps_ubicacion(query)
            return Response(resultado, status=status.HTTP_200_OK)
        except (requests.RequestException, ValueError) as exc:
            # El texto de la excepción incluye la URL con la API key: no se expone.
            logger.warning('Fallo al consultar Google Maps: %s', type(exc).__name__)
            return Response(
                {'error': 'No fue posible consultar el servicio externo.'},
                status=status.HTTP_502_BAD_GATEWAY,
            )

def cv_a_markdown(resumen: dict) -> str:
    lineas = [
        f"# {resumen['perfil']}",
        '',
        f"- Proyectos: {resumen['total_proyectos']}",
        f"- Artículos del blog: {resumen['total_articulos_blog']}",
        '',
        '## Stack tecnológico',
        '',
    ]
    lineas += [f'- {tec}: {n}' for tec, n in resumen['stack_tecnologico_frecuencia'].items()]
    lineas += ['', '## Proyectos destacados', '']
    for p in resumen['proyectos_destacados']:
        enlace = f" ({p['url']})" if p['url'] else ''
        lineas.append(f"- **{p['titulo']}**: {p['tecnologia']}{enlace}")
    lineas += ['', '## Seguridad implementada', '']
    lineas += [f'- {item}' for item in resumen['seguridad_implementada']]
    return '\n'.join(lineas) + '\n'


class InnovationCVSummaryView(APIView):
    """
    Innovación: Genera dinámicamente un resumen técnico estructurado para entrevistas
    analizando el stack tecnológico de todos los proyectos del portafolio.
    GET /api/innovation/cv-summary/
    GET /api/innovation/cv-summary/?output=markdown
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        projects = Project.objects.all().order_by('-created_at')
        posts_count = Post.objects.count()
        tech_list = [p.technology.strip() for p in projects if p.technology]
        tech_ranking = dict(Counter(tech_list).most_common())

        resumen = {
            'perfil': 'Desarrollador Backend Python & Django',
            'total_proyectos': projects.count(),
            'total_articulos_blog': posts_count,
            'stack_tecnologico_frecuencia': tech_ranking,
            'proyectos_destacados': [
                {'titulo': p.title, 'tecnologia': p.technology, 'url': p.url}
                for p in projects[:5]
            ],
            'seguridad_implementada': [
                'JWT Stateless Authentication (Simple JWT)',
                'Object-Level Permissions (Django Guardian)',
                'Rate Limiting / Throttling (DRF)',
            ]
        }

        # Se usa ?output= porque DRF reserva ?format= para elegir el renderer.
        if request.query_params.get('output') == 'markdown':
            return HttpResponse(
                cv_a_markdown(resumen),
                content_type='text/markdown; charset=utf-8',
            )
        return Response(resumen, status=status.HTTP_200_OK)
