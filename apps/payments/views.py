from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from apps.payments.filters import PaymentFilter
from apps.payments.models import Payment
from apps.payments.serializers import PaymentSerializer


@extend_schema_view(
    list=extend_schema(
        tags=["Payments"],
        summary="List payments",
        description=(
            "Returns a paginated list of payments on the authenticated "
            "user's loans. Supports filters by loan, date and amount. "
            "Filter examples: "
            "`?loan=<uuid>&payment_date__gte=2024-01-01&payment_value__gte=100`"
        ),
    ),
    create=extend_schema(
        tags=["Payments"],
        summary="Create payment",
        description="""
        Records a new payment for a loan.

        **Required fields:**
        - `loan`: loan UUID (must belong to the authenticated user)
        - `payment_date`: payment date (must be >= the loan request date
          and cannot be in the future)
        - `payment_value`: payment amount (must be > 0 and <= the current
          outstanding balance)

        **Validations:**
        - The loan must belong to the authenticated user
        - The payment date cannot be earlier than the loan request date
        - The payment date cannot be in the future
        - The payment amount cannot exceed the current outstanding balance
        """,
    ),
    retrieve=extend_schema(
        tags=["Payments"],
        summary="Retrieve payment",
        description="Returns the full details of a payment.",
    ),
    update=extend_schema(
        tags=["Payments"],
        summary="Update payment",
        description="""
        Updates every field of a payment.

        **Validations:**
        - All creation validations apply
        - The related loan must belong to the authenticated user
        """,
    ),
    partial_update=extend_schema(
        tags=["Payments"],
        summary="Partially update payment",
        description="""
        Updates specific fields of a payment.

        **Validations:**
        - All creation validations apply
        - The related loan must belong to the authenticated user
        """,
    ),
    destroy=extend_schema(
        tags=["Payments"],
        summary="Delete payment",
        description=(
            "Deletes a payment. Only payments on the user's own loans can "
            "be deleted."
        ),
    ),
)
class PaymentViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentSerializer
    filterset_class = PaymentFilter
    search_fields = ["uuid", "loan__uuid"]
    ordering_fields = [
        "payment_date",
        "payment_value",
        "created_at",
    ]
    ordering = ["-payment_date"]

    def get_queryset(self):
        return Payment.objects.filter(loan__owner=self.request.user)
