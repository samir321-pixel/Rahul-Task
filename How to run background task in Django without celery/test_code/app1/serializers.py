from rest_framework import serializers

from app1.models import Demo

class DemoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Demo
        fields = ['name','active']

        