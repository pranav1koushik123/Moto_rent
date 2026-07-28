from django.conf import settings
from django.db import models


class OTP(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="otps"
    )

    otp_code = models.CharField(
        max_length=6
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    expires_at = models.DateTimeField()

    is_used = models.BooleanField(
        default=False
    )

    class Meta:
        db_table = "otp"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.otp_code}"