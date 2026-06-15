from django.db import models

class FuelStation(models.Model):

    truckstop_id = models.IntegerField()

    name = models.CharField(max_length=255)

    address = models.CharField(max_length=255)

    city = models.CharField(max_length=100)

    state = models.CharField(max_length=20)

    fuel_price = models.FloatField()

    latitude = models.FloatField(
            null=True,
            blank=True
    )

    longitude = models.FloatField(
            null=True,
            blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["state"]),
            models.Index(fields=["fuel_price"]),
        ]