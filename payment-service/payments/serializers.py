from rest_framework import serializers

from .models import PaymentTransaction


class CreateVNPayPaymentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()

    def validate_order_id(self, value):
        if value <= 0:
            raise serializers.ValidationError("order_id must be greater than zero")
        return value


class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = [
            "id",
            "user_id",
            "order_id",
            "amount",
            "provider",
            "status",
            "vnp_txn_ref",
            "vnp_transaction_no",
            "vnp_response_code",
            "vnp_transaction_status",
            "payment_url",
            "paid_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

