from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import (
    CommunityPledge,
    ComplianceDocument,
    DocumentAccessRequest,
    FounderUpdatePost,
    GroupInterestVote,
    Interest,
    InvestorGroup,
    InvestorProfile,
    ReviewLog,
    SectorTag,
    StartupListing,
)

User = get_user_model()
FX_RATE_BDT_PER_USD = Decimal("120.00")


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "role", "phone")

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "role", "phone")


class InvestorProfileSerializer(serializers.ModelSerializer):
    preferred_sector_tags = serializers.PrimaryKeyRelatedField(
        queryset=SectorTag.objects.all(), many=True, required=False
    )

    class Meta:
        model = InvestorProfile
        fields = "__all__"
        read_only_fields = ("user",)

    def create(self, validated_data):
        tags = validated_data.pop("preferred_sector_tags", [])
        profile = InvestorProfile.objects.create(user=self.context["request"].user, **validated_data)
        profile.preferred_sector_tags.set(tags)
        return profile

    def update(self, instance, validated_data):
        tags = validated_data.pop("preferred_sector_tags", None)
        instance = super().update(instance, validated_data)
        if tags is not None:
            instance.preferred_sector_tags.set(tags)
        return instance


class StartupListingSerializer(serializers.ModelSerializer):
    sector_tags = serializers.PrimaryKeyRelatedField(queryset=SectorTag.objects.all(), many=True, required=False)

    class Meta:
        model = StartupListing
        fields = "__all__"
        read_only_fields = ("founder", "review_status")

    def validate(self, attrs):
        bdt = attrs.get("funding_ask_bdt")
        usd = attrs.get("funding_ask_usd")

        if bdt and not usd:
            attrs["funding_ask_usd"] = (Decimal(bdt) / FX_RATE_BDT_PER_USD).quantize(Decimal("0.01"))
        elif usd and not bdt:
            attrs["funding_ask_bdt"] = (Decimal(usd) * FX_RATE_BDT_PER_USD).quantize(Decimal("0.01"))
        return attrs

    def create(self, validated_data):
        tags = validated_data.pop("sector_tags", [])
        listing = StartupListing.objects.create(founder=self.context["request"].user, **validated_data)
        listing.sector_tags.set(tags)
        ReviewLog.objects.create(
            listing=listing,
            status=StartupListing.ReviewStatus.SUBMITTED,
            note="Submission received.",
            updated_by=self.context["request"].user,
        )
        return listing

    def update(self, instance, validated_data):
        tags = validated_data.pop("sector_tags", None)
        instance = super().update(instance, validated_data)
        if tags is not None:
            instance.sector_tags.set(tags)
        return instance


class ReviewLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewLog
        fields = "__all__"
        read_only_fields = ("updated_by",)


class ComplianceDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ComplianceDocument
        fields = "__all__"


class DocumentAccessRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentAccessRequest
        fields = "__all__"
        read_only_fields = ("investor",)

    def create(self, validated_data):
        return DocumentAccessRequest.objects.create(investor=self.context["request"].user, **validated_data)


class InvestorGroupSerializer(serializers.ModelSerializer):
    members = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), many=True, required=False)

    class Meta:
        model = InvestorGroup
        fields = "__all__"
        read_only_fields = ("owner",)

    def create(self, validated_data):
        members = validated_data.pop("members", [])
        group = InvestorGroup.objects.create(owner=self.context["request"].user, **validated_data)
        if members:
            group.members.set(members)
        return group


class InterestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interest
        fields = "__all__"
        read_only_fields = ("investor",)

    def create(self, validated_data):
        return Interest.objects.create(investor=self.context["request"].user, **validated_data)


class GroupInterestVoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupInterestVote
        fields = "__all__"
        read_only_fields = ("member",)

    def create(self, validated_data):
        return GroupInterestVote.objects.create(member=self.context["request"].user, **validated_data)


class FounderUpdatePostSerializer(serializers.ModelSerializer):
    class Meta:
        model = FounderUpdatePost
        fields = "__all__"


class CommunityPledgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommunityPledge
        fields = "__all__"
        read_only_fields = ("user",)

    def validate_acknowledged_non_binding(self, value):
        if not value:
            raise serializers.ValidationError("You must acknowledge the non-binding disclaimer.")
        return value

    def create(self, validated_data):
        return CommunityPledge.objects.create(user=self.context["request"].user, **validated_data)


class SectorTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = SectorTag
        fields = "__all__"
