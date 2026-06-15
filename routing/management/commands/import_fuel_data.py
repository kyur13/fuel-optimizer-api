import pandas as pd

from django.core.management.base import BaseCommand

from routing.models import FuelStation

class Command(BaseCommand):
    help = "Import fuel prices from the assessment CSV"

    def add_arguments(self, parser):
        parser.add_argument(
            "--append",
            action="store_true",
            help="Append rows instead of replacing the existing station table",
        )

    def handle(self, *args, **kwargs):

        df = pd.read_csv("fuel-prices-for-be-assessment.csv")

        if not kwargs["append"]:
            FuelStation.objects.all().delete()

        stations = []

        for _, row in df.iterrows():

            stations.append(
                FuelStation(
                    truckstop_id=row["OPIS Truckstop ID"],
                    name=str(row["Truckstop Name"]).strip(),
                    address=str(row["Address"]).strip(),
                    city=str(row["City"]).strip(),
                    state=str(row["State"]).strip(),
                    fuel_price=row["Retail Price"],
                )
            )

        FuelStation.objects.bulk_create(
            stations,
            batch_size=1000,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Imported {len(stations)} fuel stations"
            )
        )
