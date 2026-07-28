from django.urls import path

from .views import VerifyOTPAPIView,ResendOTPAPIView

urlpatterns = [
    path(
        "verify/",
        VerifyOTPAPIView.as_view(),
        name="verify-otp"
    ),
    path(
        "resend/",
        ResendOTPAPIView.as_view(),
        name="resend-otp"
    ),
]