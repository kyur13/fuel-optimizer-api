import time

from geopy.geocoders import Nominatim

from django.core.management.base import BaseCommand
from django.db.models import Q

from routing.models import FuelStation


class Command(BaseCommand):

    help = "Geocode fuel stations"

    def handle(self, *args, **kwargs):

        geolocator = Nominatim(
            user_agent="fuel_optimizer"
        )

        stations = FuelStation.objects.filter(
            Q(latitude=0) |
            Q(latitude__isnull=True)
        )[:500]

        total = stations.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"Found {total} stations"
            )
        )

        updates = []

        for index, station in enumerate(stations, start=1):

            try:

                query = (
                    f"{station.address}, "
                    f"{station.city}, "
                    f"{station.state}, USA"
                )

                location = geolocator.geocode(
                    query,
                    timeout=10
                )

                if location:

                    station.latitude = location.latitude
                    station.longitude = location.longitude

                    updates.append(station)

                    self.stdout.write(
                        self.style.SUCCESS(
                            f"[{index}/{total}] "
                            f"{station.name}"
                        )
                    )

                else:

                    self.stdout.write(
                        self.style.WARNING(
                            f"[{index}/{total}] NOT FOUND: {query}"
                        )
                    )

                # Save every 50 records
                if len(updates) >= 50:

                    FuelStation.objects.bulk_update(
                        updates,
                        ["latitude", "longitude"]
                    )

                    self.stdout.write(
                        self.style.SUCCESS(
                            f"Saved {len(updates)} records"
                        )
                    )

                    updates = []

                # Small delay only
                time.sleep(0.05)

            except Exception as e:

                self.stdout.write(
                    self.style.ERROR(
                        f"[{index}/{total}] ERROR: {str(e)}"
                    )
                )

                continue

        # Save remaining records

        if updates:

            FuelStation.objects.bulk_update(
                updates,
                ["latitude", "longitude"]
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f"Saved final {len(updates)} records"
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Geocoding Completed"
            )
        )