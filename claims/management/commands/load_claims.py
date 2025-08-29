import json
import csv
from decimal import Decimal
from datetime import datetime

from django.core.management.base import BaseCommand
from claims.models import Claim


# base commands from the cli
class Command(BaseCommand):
    help = "Load claims from JSON/CSV into database"

    def add_arguments(self, parser):
        parser.add_argument("file_path", type=str, help="Path to JSON/CSV file")


# main handler function to detect the type fo file
    def handle(self, *args, **options):
        file_path = options["file_path"]
        
        #  just for testing purposes right now
        # Clear all existing claims before loading new data
        deleted_count, _ = Claim.objects.all().delete()
        self.stdout.write(
            self.style.WARNING(f"Deleted {deleted_count} existing claims.")
        )

        try:
            if file_path.endswith(".json"):
                self.load_json(file_path)
            elif file_path.endswith(".csv"):
                self.load_csv(file_path)
            else:
                self.stderr.write("Error: Only .json or .csv files supported")
        except Exception as e:
            self.stderr.write(f"Fatal error: {str(e)}")


# loads the json file to the database
    def load_json(self, file_path):
        with open(file_path) as f:
            data = json.load(f)
        
        success = 0
        for item in data:
            try:
                Claim.objects.update_or_create(
                    id=item["id"],
                    defaults={
                        "patient_name": item["patient_name"],
                        "billed_amount": Decimal(item["billed_amount"]),
                        "paid_amount": Decimal(item["paid_amount"]),
                        "status": item["status"], 
                        "insurer_name": item["insurer_name"],
                        "discharge_date": datetime.strptime(
                            item["discharge_date"], 
                            "%Y-%m-%d" 
                        ).date(),
                    }
                )
                success += 1
            except Exception as e:
                self.stderr.write(f"Skipped claim {item.get('id')}: {str(e)}")
        
        self.stdout.write(
            self.style.SUCCESS(f"Loaded {success}/{len(data)} claims from JSON")
        )



# loads the csv file to the database
    def load_csv(self, file_path):
        with open(file_path, newline='') as csvfile:
            reader = csv.DictReader(csvfile, delimiter='|')
            data = list(reader)
            success = 0
            
            for row in data:
                try:
                    Claim.objects.update_or_create(
                        id=int(row["id"]),
                        defaults={
                            "patient_name": row["patient_name"],
                            "billed_amount": Decimal(row["billed_amount"]),
                            "paid_amount": Decimal(row["paid_amount"]),
                            "status": row["status"],
                            "insurer_name": row["insurer_name"],
                            "discharge_date": datetime.strptime(
                                row["discharge_date"], 
                                "%Y-%m-%d"
                            ).date(),
                        }
                    )
                    success += 1
                except Exception as e:
                    self.stderr.write(f"Skipped claim {row.get('id')}: {str(e)}")
        
        self.stdout.write(
            self.style.SUCCESS(f"Loaded {success}/{len(data)} claims from CSV")
        )