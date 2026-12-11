
from django.urls import path

from .views import (
    RegisterAPIView,
    LoginAPIView,
    ProfileAPIView,
)

from .password_reset_views import (
    ForgotPasswordAPIView,
    VerifyResetOTPAPIView,
    ResetPasswordAPIView
)


urlpatterns = [

    path(
        "register/",
        RegisterAPIView.as_view(),
        name="register"
    ),

    path(
        "login/",
        LoginAPIView.as_view(),
        name="login"
    ),

    path(
        "profile/",
        ProfileAPIView.as_view(),
        name="profile"
    ),

    path(
        "forgot-password/",
        ForgotPasswordAPIView.as_view(),
        name="forgot-password"
    ),

    path(
        "verify-reset-otp/",
        VerifyResetOTPAPIView.as_view(),
        name="verify-reset-otp"
    ),

    path(
        "reset-password/",
        ResetPasswordAPIView.as_view(),
        name="reset-password"
    ),

]
