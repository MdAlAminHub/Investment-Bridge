from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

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
    User,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_superuser", "is_active")
    search_fields = ("username", "email", "phone")
    fieldsets = UserAdmin.fieldsets + (("Platform Info", {"fields": ("role", "phone")}),)


@admin.register(InvestorProfile)
class InvestorProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "investor_type",
        "location",
        "preferred_stage",
        "min_ticket_bdt",
        "max_ticket_bdt",
        "co_investment_interest",
    )
    list_filter = ("investor_type", "preferred_stage", "co_investment_interest")
    search_fields = ("user__username", "user__email", "location")


@admin.register(InvestorGroup)
class InvestorGroupAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "member_count", "created_at")
    search_fields = ("name", "owner__username")
    filter_horizontal = ("members",)

    def member_count(self, obj):
        return obj.members.count()

    member_count.short_description = "Members"


@admin.register(StartupListing)
class StartupListingAdmin(admin.ModelAdmin):
    list_display = (
        "business_name",
        "founder",
        "stage",
        "review_status",
        "funding_ask_bdt",
        "funding_ask_usd",
        "is_featured",
    )
    list_filter = ("stage", "review_status", "is_featured", "sector_tags")
    search_fields = ("business_name", "founder__username", "legal_status")


@admin.register(SectorTag)
class SectorTagAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(ReviewLog)
class ReviewLogAdmin(admin.ModelAdmin):
    list_display = ("listing", "status", "updated_by", "created_at")
    list_filter = ("status",)
    search_fields = ("listing__business_name", "updated_by__username", "note")


@admin.register(ComplianceDocument)
class ComplianceDocumentAdmin(admin.ModelAdmin):
    list_display = ("listing", "doc_type", "is_private", "created_at")
    list_filter = ("doc_type", "is_private")
    search_fields = ("listing__business_name",)


@admin.register(DocumentAccessRequest)
class DocumentAccessRequestAdmin(admin.ModelAdmin):
    list_display = ("document", "investor", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("document__listing__business_name", "investor__username")


@admin.register(Interest)
class InterestAdmin(admin.ModelAdmin):
    list_display = ("listing", "investor", "created_at")
    search_fields = ("listing__business_name", "investor__username", "note")


@admin.register(GroupInterestVote)
class GroupInterestVoteAdmin(admin.ModelAdmin):
    list_display = ("group", "listing", "member", "vote", "created_at")
    list_filter = ("vote",)
    search_fields = ("group__name", "listing__business_name", "member__username")


@admin.register(FounderUpdatePost)
class FounderUpdatePostAdmin(admin.ModelAdmin):
    list_display = ("listing", "headline_milestone", "created_at")
    search_fields = ("listing__business_name", "headline_milestone")


@admin.register(CommunityPledge)
class CommunityPledgeAdmin(admin.ModelAdmin):
    list_display = ("listing", "user", "intended_amount_bdt", "acknowledged_non_binding", "created_at")
    list_filter = ("acknowledged_non_binding",)
    search_fields = ("listing__business_name", "user__username")
