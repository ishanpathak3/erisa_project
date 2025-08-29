import json
import csv

from django.core.management.base import BaseCommand
from claims.models import Claim, ClaimDetail

# base command from CLI
class Command(BaseCommand):
    help = "Load claim details from JSON/CSV into database"

    def add_arguments(self, parser):
        parser.add_argument(
            "file_path",
            type=str,
            help="Path to JSON/CSV file containing claim details"
        )

# main function to figure out file type 
    def handle(self, *args, **options):
        file_path = options["file_path"]

        #  just for testing purposes right now
        deleted_count, _ = ClaimDetail.objects.all().delete()
        self.stdout.write(
            self.style.WARNING(f"Deleted {deleted_count} existing claim details.")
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



# load json file to the database 
    def load_json(self, file_path):
        with open(file_path) as f:
            data = json.load(f)

        success = 0
        for item in data:
            try:
                claim = Claim.objects.get(id=item["claim_id"])
                ClaimDetail.objects.update_or_create(
                    claim=claim,
                    defaults={
                        "cpt_codes": item["cpt_codes"],
                        "denial_reason": item.get("denial_reason")
                    }
                )
                success += 1
            except Claim.DoesNotExist:
                self.stderr.write(
                    self.style.WARNING(f"Claim {item.get('claim_id')} not found (skipped)")
                )
            except Exception as e:
                self.stderr.write(
                    self.style.ERROR(f"Error on claim {item.get('claim_id')}: {str(e)}")
                )

        self.stdout.write(
            self.style.SUCCESS(f"\nFinished: Updated {success}/{len(data)} claim details")
        )



# loads csv file to the database 
    def load_csv(self, file_path):
        with open(file_path, newline='') as csvfile:
            reader = csv.DictReader(csvfile, delimiter='|')
            data = list(reader)
            success = 0

            for row in data:
                try:
                    claim = Claim.objects.get(id=int(row["claim_id"]))
                    ClaimDetail.objects.update_or_create(
                        claim=claim,
                        defaults={
                            "cpt_codes": row["cpt_codes"],
                            "denial_reason": row.get("denial_reason")
                        }
                    )
                    success += 1
                except Claim.DoesNotExist:
                    self.stderr.write(
                        self.style.WARNING(f"Claim {row.get('claim_id')} not found (skipped)")
                    )
                except Exception as e:
                    self.stderr.write(
                        self.style.ERROR(f"Error on claim {row.get('claim_id')}: {str(e)}")
                    )

        self.stdout.write(
            self.style.SUCCESS(f"\nFinished: Updated {success}/{len(data)} claim details")
        )