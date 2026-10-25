
from django.db.models import Sum, Avg

from apps.bikes.models import Bike
from apps.bookings.models import Booking
from apps.payments.models import Payment
from apps.reviews.models import Review


class DashboardService:

    @staticmethod
    def get_dashboard_data():
        # -------------------------
        # Bike Statistics
        # -------------------------

        total_bikes = Bike.objects.count()

        available_bikes = Bike.objects.filter(
            status=Bike.BikeStatus.AVAILABLE
        ).count()

        under_maintenance_bikes = Bike.objects.filter(
            status=Bike.BikeStatus.MAINTENANCE
        ).count()

        booked_bikes = Bike.objects.filter(
            status=Bike.BikeStatus.BOOKED
        ).count()

        sold_bikes = Bike.objects.filter(
            status=Bike.BikeStatus.SOLD
        ).count()

        # -------------------------
        # Booking Statistics
        # -------------------------

        active_bookings = Booking.objects.filter(
            booking_status=Booking.BookingStatus.ACTIVE
        ).count()

        completed_bookings = Booking.objects.filter(
            booking_status=Booking.BookingStatus.COMPLETED
        ).count()

        cancelled_bookings = Booking.objects.filter(
            booking_status=Booking.BookingStatus.CANCELLED
        ).count()

        # -------------------------
        # Payment Statistics
        # -------------------------

        total_revenue = Payment.objects.filter(
            payment_status=Payment.PaymentStatus.SUCCESS
        ).aggregate(
            total=Sum("amount")
        )["total"] or 0

        pending_payments = Payment.objects.filter(
            payment_status=Payment.PaymentStatus.PENDING
        ).count()

        # -------------------------
        # Review Statistics
        # -------------------------

        total_reviews = Review.objects.count()

        average_rating = Review.objects.aggregate(
            average=Avg("rating")
        )["average"] or 0

        # -------------------------
        # Return Admin Dashboard Data
        # -------------------------

        return {
            "total_bikes": total_bikes,
            "available_bikes": available_bikes,
            "under_maintenance_bikes": under_maintenance_bikes,
            "booked_bikes": booked_bikes,
            "sold_bikes": sold_bikes,

            "active_bookings": active_bookings,
            "completed_bookings": completed_bookings,
            "cancelled_bookings": cancelled_bookings,

            "total_revenue": total_revenue,
            "pending_payments": pending_payments,

            "total_reviews": total_reviews,
            "average_rating": average_rating,
        }

    @staticmethod
    def get_user_dashboard_data(user):
        # -------------------------
        # Current Booking
        # -------------------------

        current_booking = Booking.objects.filter(
            user=user,
            booking_status=Booking.BookingStatus.ACTIVE
        ).select_related("bike").first()

        if current_booking:
            current_booking_data = {
                "booking_id": current_booking.booking_id,
                "bike_id": current_booking.bike_id,
                "bike_name": current_booking.bike.name,
                "rented_at": current_booking.rented_at,
                "expected_return": current_booking.expected_return,
                "booking_status": current_booking.booking_status,
            }
        else:
            current_booking_data = None

        # -------------------------
        # Booking Summary
        # -------------------------

        bookings = Booking.objects.filter(user=user)

        total_bookings = bookings.count()

        active_bookings = bookings.filter(
            booking_status=Booking.BookingStatus.ACTIVE
        ).count()

        completed_bookings = bookings.filter(
            booking_status=Booking.BookingStatus.COMPLETED
        ).count()

        cancelled_bookings = bookings.filter(
            booking_status=Booking.BookingStatus.CANCELLED
        ).count()

        # -------------------------
        # Payment Summary
        # -------------------------

        payments = Payment.objects.filter(
            booking__user=user
        )

        successful_payments = payments.filter(
            payment_status=Payment.PaymentStatus.SUCCESS
        )

        total_paid = successful_payments.aggregate(
            total=Sum("amount")
        )["total"] or 0

        pending_payments = payments.filter(
            payment_status=Payment.PaymentStatus.PENDING
        ).count()

        # -------------------------
        # Review Summary
        # -------------------------

        reviews = Review.objects.filter(
            booking__user=user
        )

        total_reviews = reviews.count()

        average_rating = reviews.aggregate(
            average=Avg("rating")
        )["average"] or 0

        # -------------------------
        # Return User Dashboard Data
        # -------------------------

        return {
            "profile": {
                "username": user.username,
                "email": user.email,
                "phone_number": user.phone_number,
                "license_number": user.license_number,
            },

            "current_booking": current_booking_data,

            "booking_summary": {
                "total": total_bookings,
                "active": active_bookings,
                "completed": completed_bookings,
                "cancelled": cancelled_bookings,
            },

            "payment_summary": {
                "total_paid": total_paid,
                "successful_payments": successful_payments.count(),
                "pending_payments": pending_payments,
            },

            "review_summary": {
                "total": total_reviews,
                "average_rating": average_rating,
            },
        }
