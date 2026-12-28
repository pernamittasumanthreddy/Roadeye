from rest_framework import serializers

from apps.accounts.models import Department, LoginActivity, Municipality, Role, User, Ward


class MunicipalitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Municipality
        fields = ["id", "name", "code", "state", "city", "center_latitude", "center_longitude"]


class DepartmentSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source="municipality.name", read_only=True)

    class Meta:
        model = Department
        fields = ["id", "municipality", "municipality_name", "name", "code", "head_name", "contact_email"]


class WardSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source="municipality.name", read_only=True)

    class Meta:
        model = Ward
        fields = [
            "id",
            "municipality",
            "municipality_name",
            "ward_number",
            "name",
            "zone",
            "center_latitude",
            "center_longitude",
            "boundary_geojson",
            "population_estimate",
        ]


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "code", "name", "description", "permissions_json", "is_system"]


class UserSummarySerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True, default="Public User")
    department_name = serializers.CharField(source="department.name", read_only=True, default="")
    municipality_name = serializers.CharField(source="municipality.name", read_only=True, default="")

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone",
            "employee_id",
            "avatar_initials",
            "role",
            "role_code",
            "role_name",
            "department",
            "department_name",
            "municipality",
            "municipality_name",
            "is_active",
            "last_login",
            "created_at",
        ]
        read_only_fields = ["id", "last_login", "created_at", "avatar_initials"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["email", "full_name", "phone", "password"]

    def create(self, validated_data):
        citizen_role, _ = Role.objects.get_or_create(
            code="citizen",
            defaults={"name": "Public Complaint User", "description": "Citizen reporter"},
        )
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, role=citizen_role, **validated_data)


class LoginActivitySerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source="user.email", read_only=True, default="")

    class Meta:
        model = LoginActivity
        fields = ["id", "user", "user_email", "email_attempted", "success", "ip_address", "user_agent", "reason", "created_at"]


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8)
