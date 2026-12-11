"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/bikes/",include("apps.bikes.urls")),
      path(
        "api/accounts/",
        include("apps.accounts.urls")
    ),
     # OTP APIs
    path("api/otp/", include("apps.otp.urls")),
    path("api/bookings/",include("apps.bookings.urls")),
    path(
    "api/reviews/",
    include("apps.reviews.urls")
    ),
    path(
        "api/payments/",
        include("apps.payments.urls")
    ),
    path(
        "api/dashboard/",
        include("apps.dashboard.urls")
    ),
    path(
        "api/dashboard/",
        include("apps.dashboard.urls")
    ),

    path(
    "api/schema/",
    SpectacularAPIView.as_view(),
    name="schema",
    ),

    path(
    "api/docs/",
    SpectacularSwaggerView.as_view(
        url_name="schema"
    ),                   #<-OpenAPI JSON schema
    name="swagger-ui",
    ),    #<-Swagger UI
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)