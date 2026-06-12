from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Address, UserProfile

User = get_user_model()


class UserRegisterSerializer(serializers.ModelSerializer):
	password = serializers.CharField(write_only=True, min_length=6)
	phone = serializers.CharField(required=False, allow_null=True, allow_blank=True)

	class Meta:
		model = User
		fields = [
			"email",
			"password",
			"full_name",
			"phone",
		]

	def create(self, validated_data):
		password = validated_data.pop("password")
		user = User(**validated_data)
		user.set_password(password)
		user.role = User._meta.get_field("role").default
		user.save()
		UserProfile.objects.create(user=user)
		return user


class UserMeSerializer(serializers.ModelSerializer):
	gender = serializers.CharField(source="profile.gender", allow_null=True, required=False)
	date_of_birth = serializers.DateField(source="profile.date_of_birth", allow_null=True, required=False)
	bio = serializers.CharField(source="profile.bio", allow_null=True, required=False)

	class Meta:
		model = User
		fields = [
			"id",
			"email",
			"full_name",
			"phone",
			"avatar_url",
			"role",
			"is_active",
			"gender",
			"date_of_birth",
			"bio",
		]


class UserProfileUpdateSerializer(serializers.Serializer):
	full_name = serializers.CharField(required=False)
	phone = serializers.CharField(required=False, allow_blank=True, allow_null=True)
	avatar_url = serializers.URLField(required=False, allow_null=True)
	gender = serializers.ChoiceField(
		choices=UserProfile.Gender.choices,
		required=False,
		allow_null=True,
	)
	date_of_birth = serializers.DateField(required=False, allow_null=True)
	bio = serializers.CharField(required=False, allow_null=True, allow_blank=True)

	def update(self, instance, validated_data):
		user = instance
		profile = getattr(user, "profile", None)
		if profile is None:
			profile = UserProfile.objects.create(user=user)

		user.full_name = validated_data.get("full_name", user.full_name)
		if "phone" in validated_data:
			user.phone = validated_data.get("phone")
		if "avatar_url" in validated_data:
			user.avatar_url = validated_data.get("avatar_url")
		user.save()

		if "gender" in validated_data:
			profile.gender = validated_data.get("gender")
		if "date_of_birth" in validated_data:
			profile.date_of_birth = validated_data.get("date_of_birth")
		if "bio" in validated_data:
			profile.bio = validated_data.get("bio")
		profile.save()

		return user


class AddressSerializer(serializers.ModelSerializer):
	class Meta:
		model = Address
		fields = [
			"id",
			"receiver_name",
			"phone",
			"house_number",
			"district",
			"province",
			"is_default",
			"created_at",
			"updated_at",
		]
		read_only_fields = ["id", "created_at", "updated_at"]
