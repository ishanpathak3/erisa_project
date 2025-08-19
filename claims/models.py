from django.db import models
from django.contrib.auth.models import User
# Create your models here.

# model for claim list view


class Claim(models.Model):
    STATUS_CHOICES = [
        ("Denied", "Denied"),
        ("Under Review", "Under Review"),
        ("Paid", "Paid"),
    ]

    id = models.BigIntegerField(primary_key=True)
    patient_name = models.CharField(max_length=255)
    billed_amount = models.DecimalField(max_digits=12, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    insurer_name = models.CharField(max_length=255)
    discharge_date = models.DateField()

    def __str__(self):
        return (
            f"ID: {self.id}, "
            f"Patient: {self.patient_name}, "
            f"Billed: ${self.billed_amount}, "
            f"Paid: ${self.paid_amount}, "
            f"Status: {self.status}, "
            f"Insurer: {self.insurer_name}, "
            f"Discharge: {self.discharge_date}"
        )


# model for claim detail view
class ClaimDetail(models.Model):
    claim = models.OneToOneField(
        Claim, on_delete=models.CASCADE, related_name="detail")
    cpt_codes = models.TextField()
    denial_reason = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Details for Claim {self.claim.id}"


# model for user notes
class Note(models.Model):
    claim = models.ForeignKey(
        Claim, on_delete=models.CASCADE, related_name="notes")
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, null=True, blank=True)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

#  user can be null since i am not implementing login yet thus using anonymous
    def __str__(self):
        user_display = self.user.username if self.user else "Anonymous"
        return f"Note on {self.claim.id} by {user_display}"


# model for flags
class Flag(models.Model):
    claim = models.ForeignKey(
        'Claim',
        on_delete=models.CASCADE,
        related_name='flags'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    reason = models.CharField(
        max_length=255,
        default='No reason provided',
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    @classmethod
    def toggle_flag(cls, claim, user=None, reason=''):
        
        active_flag = cls.objects.filter(claim=claim, is_active=True).first()

        if active_flag:
            active_flag.is_active = False
            active_flag.save()
            return None
        else:
            return cls.objects.create(
                claim=claim,
                user=user,
                reason=reason or 'No reason provided',
                is_active=True
            )
