from rest_framework import serializers
from portfolio.models import Project
from blog.models import Post

class ProjectSerializer(serializers.ModelSerializer):
    owner_username = serializers.ReadOnlyField(source='owner.username')

    class Meta:
        model = Project
        fields = ('id', 'title', 'description', 'technology', 'image', 'url', 'owner_username', 'created_at')
        read_only_fields = ('id', 'owner_username', 'created_at')

class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ('id', 'title', 'description', 'image', 'date')
        read_only_fields = ('id',)
