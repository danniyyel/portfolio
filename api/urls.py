from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    ProjectViewSet,
    PostViewSet,
    GoogleMapsLocationView,
    InnovationCVSummaryView,
)

router = DefaultRouter()
router.register(r'projects', ProjectViewSet, basename='api-projects')
router.register(r'posts', PostViewSet, basename='api-posts')

urlpatterns = [
    path('', include(router.urls)),
    # Autenticación JWT
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # Integración Externa (Google Maps)
    path('external/ubicacion/', GoogleMapsLocationView.as_view(), name='external_location'),
    # Innovación
    path('innovation/cv-summary/', InnovationCVSummaryView.as_view(), name='innovation_cv_summary'),
]
