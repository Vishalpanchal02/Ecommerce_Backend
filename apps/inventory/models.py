from django.db import models


class Inventory(models.Model):
    stock = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
