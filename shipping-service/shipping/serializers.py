from rest_framework import serializers

from .models import Shipment, ShippingProvider, ShippingStatus


class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = [
            "id",
            "user_id",
            "order_id",
            "status",
            "provider",
            "tracking_code",
            "shipping_fee",
            "receiver_name",
            "receiver_phone",
            "house_number",
            "ward",
            "province",
            "note",
            "estimated_delivery_date",
            "delivered_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class CreateShipmentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    receiver_name = serializers.CharField(max_length=255)
    receiver_phone = serializers.CharField(max_length=20)
    house_number = serializers.CharField(max_length=255)
    ward = serializers.CharField(max_length=100)
    province = serializers.CharField(max_length=100)
    shipping_fee = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        min_value=0,
    )
    provider = serializers.ChoiceField(choices=ShippingProvider.choices, required=False)
    tracking_code = serializers.CharField(max_length=100, required=False, allow_blank=True)
    note = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    estimated_delivery_date = serializers.DateField(required=False, allow_null=True)

    def validate_order_id(self, value):
        if value <= 0:
            raise serializers.ValidationError("order_id must be greater than zero")
        return value


class InternalCreateShipmentSerializer(CreateShipmentSerializer):
    pass


class UpdateShipmentStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=ShippingStatus.choices)

