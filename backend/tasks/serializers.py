from rest_framework import serializers
from .models import Task

class TaskSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'user', 'username', 'title', 'description', 'completed', 'image', 'image_url', 'created_at']
        read_only_fields = ['id', 'user', 'username', 'image_url', 'created_at']

    def get_image_url(self, obj):
        if not obj.image:
            return None

        request = self.context.get('request')
        url = obj.image.url

        if request:
            return request.build_absolute_uri(url)

        return url
