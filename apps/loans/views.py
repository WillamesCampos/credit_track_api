from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from apps.loans.filters import LoanFilter
from apps.loans.models import Loan
from apps.loans.serializers import LoanListSerializer, LoanSerializer


@extend_schema_view(
    list=extend_schema(
        tags=["Loans"],
        summary="List loans",
        description=(
            "Returns a paginated list of the authenticated user's loans. "
            "Supports filters by date, amount, interest rate, bank and "
            "customer. "
            "Filter examples: "
            "`?request_date__gte=2024-01-01&amount__gte=1000&bank=Bank`"
        ),
    ),
    create=extend_schema(
        tags=["Loans"],
        summary="Create loan",
        description="""
        Creates a new loan for the authenticated user.

        **Required fields:**
        - `amount`: nominal loan amount (must be > 0)
        - `interest_rate`: monthly interest rate (must be >= 0.1%)
        - `bank`: bank information (text)
        - `customer`: customer information (text)

        **Automatic fields:**
        - `uuid`: unique identifier, generated automatically
        - `request_date`: request date (default: today)
        - `request_ip`: source IP, captured automatically
        """,
    ),
    retrieve=extend_schema(
        tags=["Loans"],
        summary="Retrieve loan",
        description="""
        Returns the full details of a loan, including:
        - Basic loan information
        - Total paid so far
        - Current outstanding balance (with compound interest and IOF)
        - Total IOF amount
        """,
    ),
    update=extend_schema(
        tags=["Loans"],
        summary="Update loan",
        description="""
        Updates every field of a loan.

        **Restrictions:**
        - Critical fields (`amount`, `interest_rate`, `bank`, `customer`,
          `owner`) are locked once the loan has payments.
        """,
    ),
    partial_update=extend_schema(
        tags=["Loans"],
        summary="Partially update loan",
        description="""
        Updates specific fields of a loan.

        **Restrictions:**
        - Critical fields (`amount`, `interest_rate`, `bank`, `customer`,
          `owner`) are locked once the loan has payments.
        """,
    ),
    destroy=extend_schema(
        tags=["Loans"],
        summary="Delete loan",
        description=(
            "Deletes a loan. Only loans without payments can be deleted."
        ),
    ),
)
class LoanViewSet(viewsets.ModelViewSet):
    filterset_class = LoanFilter
    search_fields = ["bank", "customer", "uuid"]
    ordering_fields = [
        "request_date",
        "amount",
        "interest_rate",
        "created_at",
    ]
    ordering = ["-request_date"]

    def get_queryset(self):
        """Filter loans to only show those owned by the authenticated user."""
        queryset = Loan.objects.filter(owner=self.request.user)
        # Prefetch payments to avoid N+1 queries when calculating totals
        queryset = queryset.prefetch_related("payments")
        return queryset

    def get_serializer_class(self):
        if self.action == "list":
            return LoanListSerializer
        return LoanSerializer
