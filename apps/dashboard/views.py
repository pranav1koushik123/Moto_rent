from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .services import DashboardService
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAdminUser

class DashboardView(APIView):
    permission_classes=[IsAdminUser]
    @extend_schema(
    summary="Get admin dashboard",
    description="Returns overall dashboard information for the rental system."
    )
    
    def get(self,request):
        data=DashboardService.get_dashboard_data()

        return Response(data)
class UserDashboardView(APIView):
    permission_classes=[IsAuthenticated]
    @extend_schema(
        summary="Get user dashboard",
        description=(
            "Returns dashboard information for the authenticated user, "
            "including profile details, current booking, booking summary, "
            "payment summary, and review summary."
        )
    )
    def get(self,request):
        data=DashboardService.get_user_dashboard_data(
            request.user
        )
        return Response(data)