from django.contrib import admin

from .models import PaymentTransaction


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "order_id",
        "user_id",
        "amount",
        "provider",
        "status",
        "vnp_txn_ref",
        "vnp_transaction_no",
        "created_at",
        "paid_at",
    ]
    search_fields = [
        "vnp_txn_ref",
        "vnp_transaction_no",
        "=order_id",
        "=user_id",
    ]
    list_filter = [
        "provider",
        "status",
        "created_at",
    ]
