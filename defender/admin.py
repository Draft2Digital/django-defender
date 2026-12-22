import ipaddress

from django.contrib import admin
from .models import AccessAttempt


@admin.register(AccessAttempt)
class AccessAttemptAdmin(admin.ModelAdmin):
    """ Access attempt admin config """

    list_display = (
        "attempt_time",
        "ip_address",
        "user_agent",
        "username",
        "path_info",
        "login_valid",
    )

    # Exact matches only (see get_search_results): a "contains" search
    # can't use an index and scans the whole table.
    search_fields = [
        "=ip_address",
        "=username",
    ]
    search_help_text = "Search by a full IP address, or a full username (any case)."

    # Counting every row of a large table on each search is slow.
    show_full_result_count = False

    date_hierarchy = "attempt_time"

    fieldsets = (
        (None, {"fields": ("path_info", "login_valid")}),
        ("Meta Data", {"fields": ("user_agent", "ip_address")}),
    )

    def get_search_results(self, request, queryset, search_term):
        """An IP address matches ip_address exactly, anything else matches
        username in any case, so each search uses an index."""
        search_term = search_term.strip()
        if not search_term:
            return queryset, False
        try:
            ip_address = ipaddress.ip_address(search_term)
        except ValueError:
            return queryset.filter(username__iexact=search_term), False
        return queryset.filter(ip_address=str(ip_address)), False
