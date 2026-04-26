from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class User(AbstractUser):
    class Role(models.TextChoices):
        FOUNDER = "founder", "Founder"
        INVESTOR = "investor", "Investor"
        ADMIN = "admin", "Admin"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.FOUNDER)
    phone = models.CharField(max_length=30, blank=True)


class InvestorProfile(TimeStampedModel):
    class InvestorType(models.TextChoices):
        INDIVIDUAL = "individual_angel", "Individual Angel"
        FAMILY_OFFICE = "family_office", "Family Office"
        CORPORATE = "corporate_venture", "Corporate Venture"
        CLUB = "investment_club", "Investment Club"
        DIASPORA = "diaspora_investor", "Diaspora Investor"

    class Stage(models.TextChoices):
        IDEA = "idea", "Idea"
        PROTOTYPE = "prototype", "Prototype"
        EARLY_REVENUE = "early_revenue", "Early Revenue"
        GROWTH = "growth", "Growth"
        EXPANSION = "expansion", "Expansion"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="investor_profile")
    investor_type = models.CharField(max_length=40, choices=InvestorType.choices)
    location = models.CharField(max_length=120)
    preferred_stage = models.CharField(max_length=30, choices=Stage.choices)
    min_ticket_bdt = models.DecimalField(max_digits=14, decimal_places=2)
    max_ticket_bdt = models.DecimalField(max_digits=14, decimal_places=2)
    co_investment_interest = models.CharField(max_length=20, default="maybe")
    decision_timeline_days = models.PositiveIntegerField(default=30)
    value_beyond_capital = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} Investor Profile"


class InvestorGroup(TimeStampedModel):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    investment_thesis = models.TextField(blank=True)
    logo = models.ImageField(upload_to="group_logos/", blank=True, null=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_groups")
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="investor_groups", blank=True)

    def __str__(self):
        return self.name


class StartupListing(TimeStampedModel):
    class Stage(models.TextChoices):
        IDEA = "idea", "Idea"
        PROTOTYPE = "prototype", "Prototype"
        EARLY_REVENUE = "early_revenue", "Early Revenue"
        GROWTH = "growth", "Growth"
        EXPANSION = "expansion", "Expansion"

    class ReviewStatus(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        UNDER_REVIEW = "under_review", "Under Review"
        INFO_REQUESTED = "info_requested", "Info Requested"
        DECISION_MADE = "decision_made", "Decision Made"
        LIVE = "live", "Live & Active"
        REJECTED = "rejected", "Rejected"

    founder = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="listings")
    business_name = models.CharField(max_length=255)
    problem_statement = models.TextField()
    solution = models.TextField()
    target_market = models.TextField()
    business_model = models.TextField()
    team = models.TextField()
    traction = models.TextField(blank=True)
    funding_ask_bdt = models.DecimalField(max_digits=14, decimal_places=2)
    funding_ask_usd = models.DecimalField(max_digits=14, decimal_places=2)
    use_of_funds = models.TextField()
    growth_plan = models.TextField()
    legal_status = models.CharField(max_length=255)
    pitch_deck = models.FileField(upload_to="pitch_decks/", blank=True, null=True)
    stage = models.CharField(max_length=30, choices=Stage.choices, default=Stage.IDEA)
    review_status = models.CharField(max_length=30, choices=ReviewStatus.choices, default=ReviewStatus.SUBMITTED)
    is_featured = models.BooleanField(default=False)

    def __str__(self):
        return self.business_name


class SectorTag(models.Model):
    name = models.CharField(max_length=100, unique=True)
    listings = models.ManyToManyField(StartupListing, related_name="sector_tags", blank=True)
    investor_profiles = models.ManyToManyField(InvestorProfile, related_name="preferred_sector_tags", blank=True)

    def __str__(self):
        return self.name


class ReviewLog(TimeStampedModel):
    listing = models.ForeignKey(StartupListing, on_delete=models.CASCADE, related_name="review_logs")
    status = models.CharField(max_length=30, choices=StartupListing.ReviewStatus.choices)
    note = models.TextField(blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)


class ComplianceDocument(TimeStampedModel):
    class DocType(models.TextChoices):
        RJSC = "rjsc_certificate", "RJSC Certificate"
        TRADE_LICENSE = "trade_license", "Trade License"
        TIN = "tin_certificate", "TIN Certificate"
        VAT = "vat_registration", "VAT Registration"
        MOA_AOA = "moa_aoa", "Memorandum & Articles"
        AUDITED_FINANCIALS = "audited_financials", "Audited Financials"
        MANAGEMENT_ACCOUNTS = "management_accounts", "Management Accounts"
        BANK_STATEMENT = "bank_statement", "Bank Statement"
        PITCH_DECK = "pitch_deck", "Pitch Deck"
        CAP_TABLE = "cap_table", "Cap Table"

    listing = models.ForeignKey(StartupListing, on_delete=models.CASCADE, related_name="documents")
    doc_type = models.CharField(max_length=50, choices=DocType.choices)
    file = models.FileField(upload_to="documents/")
    is_private = models.BooleanField(default=True)

    class Meta:
        unique_together = ("listing", "doc_type")


class DocumentAccessRequest(TimeStampedModel):
    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        APPROVED = "approved", "Approved"
        DENIED = "denied", "Denied"

    document = models.ForeignKey(ComplianceDocument, on_delete=models.CASCADE, related_name="access_requests")
    investor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="document_requests")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)

    class Meta:
        unique_together = ("document", "investor")


class Interest(TimeStampedModel):
    listing = models.ForeignKey(StartupListing, on_delete=models.CASCADE, related_name="interests")
    investor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interests")
    note = models.TextField(blank=True)

    class Meta:
        unique_together = ("listing", "investor")


class GroupInterestVote(TimeStampedModel):
    class Vote(models.TextChoices):
        YES = "yes", "Yes"
        NO = "no", "No"
        MAYBE = "maybe", "Maybe"

    group = models.ForeignKey(InvestorGroup, on_delete=models.CASCADE, related_name="votes")
    listing = models.ForeignKey(StartupListing, on_delete=models.CASCADE, related_name="group_votes")
    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="group_votes")
    vote = models.CharField(max_length=10, choices=Vote.choices, default=Vote.MAYBE)

    class Meta:
        unique_together = ("group", "listing", "member")


class FounderUpdatePost(TimeStampedModel):
    listing = models.ForeignKey(StartupListing, on_delete=models.CASCADE, related_name="monthly_updates")
    headline_milestone = models.CharField(max_length=255)
    revenue_update = models.TextField(blank=True)
    user_growth_update = models.TextField(blank=True)
    team_update = models.TextField(blank=True)
    key_challenge = models.TextField()
    what_we_need = models.TextField()
    next_month_goal = models.TextField()


class CommunityPledge(TimeStampedModel):
    listing = models.ForeignKey(StartupListing, on_delete=models.CASCADE, related_name="pledges")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pledges")
    intended_amount_bdt = models.DecimalField(max_digits=14, decimal_places=2)
    acknowledged_non_binding = models.BooleanField(default=False)

    class Meta:
        unique_together = ("listing", "user")
