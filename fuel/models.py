from django.db import models


class FuelStation(models.Model):
    truckstop_name = models.CharField(max_length=256)
    address = models.CharField(max_length=512, blank=True)
    city = models.CharField(max_length=128)
    state = models.CharField(max_length=16)
    latitude = models.FloatField(db_index=True)
    longitude = models.FloatField(db_index=True)
    retail_price = models.DecimalField(max_digits=6, decimal_places=3, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=["latitude"]),
            models.Index(fields=["longitude"]),
            models.Index(fields=["retail_price"]),
        ]
        ordering = ["retail_price", "city", "state"]

    def __str__(self) -> str:
        return f"{self.truckstop_name} ({self.city}, {self.state})"
