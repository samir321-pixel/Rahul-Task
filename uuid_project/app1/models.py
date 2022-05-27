from django.db import models
import uuid


class Product(models.Model):
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True,editable=False)
    title = models.CharField(max_length=255)
    price = models.IntegerField()
    print("Good Afternoon")

    def __str__(self):
        return self.title
