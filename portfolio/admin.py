from django.contrib import admin
from guardian.admin import GuardedModelAdmin
from .models import Project

@admin.register(Project)
class ProjectAdmin(GuardedModelAdmin):
    list_display = ('title', 'technology', 'owner', 'created_at')
