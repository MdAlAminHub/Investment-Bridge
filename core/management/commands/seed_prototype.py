from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import (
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


class Command(BaseCommand):
    help = "Seed prototype data across all platform models."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Seeding prototype data..."))

        founder_1, _ = User.objects.get_or_create(
            username="founder_rahim",
            defaults={
                "email": "rahim@agritechbd.com",
                "role": User.Role.FOUNDER,
                "phone": "+8801711000001",
            },
        )
        founder_1.set_password("Pass@1234")
        founder_1.save()

        founder_2, _ = User.objects.get_or_create(
            username="founder_nadia",
            defaults={
                "email": "nadia@healthsyncbd.com",
                "role": User.Role.FOUNDER,
                "phone": "+8801711000002",
            },
        )
        founder_2.set_password("Pass@1234")
        founder_2.save()

        investor_1, _ = User.objects.get_or_create(
            username="investor_imran",
            defaults={
                "email": "imran@angelmail.com",
                "role": User.Role.INVESTOR,
                "phone": "+8801811000001",
            },
        )
        investor_1.set_password("Pass@1234")
        investor_1.save()

        investor_2, _ = User.objects.get_or_create(
            username="investor_sadia",
            defaults={
                "email": "sadia@diasporacap.com",
                "role": User.Role.INVESTOR,
                "phone": "+447700900111",
            },
        )
        investor_2.set_password("Pass@1234")
        investor_2.save()

        sector_names = [
            "Fintech / MFS",
            "Agritech",
            "HealthTech",
            "EdTech",
            "RMG-Tech",
            "Climate / GreenTech",
            "LogisTech",
            "E-Commerce",
            "FoodTech",
            "HR / WorkTech",
            "Retail / SME Tools",
            "Social Impact",
        ]
        sectors = {}
        for name in sector_names:
            sector, _ = SectorTag.objects.get_or_create(name=name)
            sectors[name] = sector

        listing_1, _ = StartupListing.objects.get_or_create(
            business_name="KrishiConnect",
            defaults={
                "founder": founder_1,
                "problem_statement": "Small farmers struggle with pricing, demand visibility, and crop planning across districts in Bangladesh.",
                "solution": "A mobile platform that connects farmers to verified buyers and predicts demand based on seasonal and local trends.",
                "target_market": "Primary users are small and medium farmers across Rajshahi, Rangpur, and Khulna with expansion to South Asia.",
                "business_model": "Commission per order, SaaS subscription for wholesalers, and embedded finance referral revenue.",
                "team": "Rahim (CEO), Farzana (COO), Tanvir (CTO) with combined 16 years in agri and software.",
                "traction": "4,800 farmers onboarded, 190 buyers, BDT 18 lakh monthly GMV.",
                "funding_ask_bdt": Decimal("12000000.00"),
                "funding_ask_usd": Decimal("100000.00"),
                "use_of_funds": "40% tech, 30% district sales, 20% operations, 10% compliance.",
                "growth_plan": "Launch in 6 new districts and achieve BDT 50 lakh monthly GMV in 12 months.",
                "legal_status": "RJSC registered, trade license valid, TIN available.",
                "stage": StartupListing.Stage.EARLY_REVENUE,
                "review_status": StartupListing.ReviewStatus.LIVE,
                "is_featured": True,
            },
        )
        listing_1.sector_tags.set([sectors["Agritech"], sectors["Social Impact"]])

        listing_2, _ = StartupListing.objects.get_or_create(
            business_name="HealthSync BD",
            defaults={
                "founder": founder_2,
                "problem_statement": "Patients in tier-2 cities face delayed diagnostics and fragmented post-visit communication with clinics.",
                "solution": "Clinic SaaS plus patient app for telemedicine, digital prescriptions, and follow-up reminders.",
                "target_market": "Private diagnostic centers, clinics, and urban families in Bangladesh.",
                "business_model": "Monthly clinic subscription with transaction fee for tele-consultation and lab booking.",
                "team": "Nadia (CEO), Jaber (Product), Dr. Nabila (Medical Advisor).",
                "traction": "12 clinics subscribed, 6,200 patient registrations, BDT 6.5 lakh ARR run-rate.",
                "funding_ask_bdt": Decimal("18000000.00"),
                "funding_ask_usd": Decimal("150000.00"),
                "use_of_funds": "50% product and integrations, 30% clinic sales, 20% support team.",
                "growth_plan": "Reach 60 clinics and positive unit economics in Dhaka and Chattogram within 12 months.",
                "legal_status": "RJSC registered, trade license active, VAT pending.",
                "stage": StartupListing.Stage.PROTOTYPE,
                "review_status": StartupListing.ReviewStatus.UNDER_REVIEW,
                "is_featured": False,
            },
        )
        listing_2.sector_tags.set([sectors["HealthTech"]])

        profile_1, _ = InvestorProfile.objects.get_or_create(
            user=investor_1,
            defaults={
                "investor_type": InvestorProfile.InvestorType.INDIVIDUAL,
                "location": "Dhaka, Bangladesh",
                "preferred_stage": InvestorProfile.Stage.EARLY_REVENUE,
                "min_ticket_bdt": Decimal("1000000.00"),
                "max_ticket_bdt": Decimal("10000000.00"),
                "co_investment_interest": "yes",
                "decision_timeline_days": 30,
                "value_beyond_capital": "Go-to-market guidance, local distribution partnerships.",
            },
        )
        profile_1.preferred_sector_tags.set([sectors["Agritech"], sectors["Fintech / MFS"]])

        profile_2, _ = InvestorProfile.objects.get_or_create(
            user=investor_2,
            defaults={
                "investor_type": InvestorProfile.InvestorType.DIASPORA,
                "location": "London, UK",
                "preferred_stage": InvestorProfile.Stage.GROWTH,
                "min_ticket_bdt": Decimal("5000000.00"),
                "max_ticket_bdt": Decimal("30000000.00"),
                "co_investment_interest": "maybe",
                "decision_timeline_days": 45,
                "value_beyond_capital": "UK market access and healthcare partnerships.",
            },
        )
        profile_2.preferred_sector_tags.set([sectors["HealthTech"], sectors["Climate / GreenTech"]])

        group, _ = InvestorGroup.objects.get_or_create(
            name="Bangladesh Angels Prototype Group",
            defaults={
                "description": "Sample syndicate for prototype testing and pipeline review.",
                "investment_thesis": "Early-revenue startups in underserved but high-growth sectors.",
                "owner": investor_1,
            },
        )
        group.members.set([investor_1, investor_2])

        review_entries = [
            (listing_1, StartupListing.ReviewStatus.SUBMITTED, "Initial submission received.", founder_1),
            (listing_1, StartupListing.ReviewStatus.UNDER_REVIEW, "Documents validated by admin.", investor_1),
            (listing_1, StartupListing.ReviewStatus.LIVE, "Approved and made live.", investor_1),
            (listing_2, StartupListing.ReviewStatus.SUBMITTED, "Initial submission received.", founder_2),
            (listing_2, StartupListing.ReviewStatus.UNDER_REVIEW, "Legal docs under verification.", investor_1),
        ]
        for listing, status, note, updater in review_entries:
            ReviewLog.objects.get_or_create(
                listing=listing,
                status=status,
                note=note,
                updated_by=updater,
            )

        for doc_type in [
            ComplianceDocument.DocType.RJSC,
            ComplianceDocument.DocType.TRADE_LICENSE,
            ComplianceDocument.DocType.TIN,
            ComplianceDocument.DocType.PITCH_DECK,
            ComplianceDocument.DocType.CAP_TABLE,
        ]:
            doc, created = ComplianceDocument.objects.get_or_create(
                listing=listing_1,
                doc_type=doc_type,
                defaults={"is_private": True, "file": ContentFile(b"Prototype document", name=f"{doc_type}.txt")},
            )
            if created and not doc.file:
                doc.file.save(f"{doc_type}.txt", ContentFile(b"Prototype document"), save=True)

        requested_doc = ComplianceDocument.objects.filter(listing=listing_1).first()
        if requested_doc:
            DocumentAccessRequest.objects.get_or_create(
                document=requested_doc,
                investor=investor_2,
                defaults={"status": DocumentAccessRequest.Status.REQUESTED},
            )

        Interest.objects.get_or_create(
            listing=listing_1,
            investor=investor_1,
            defaults={"note": "Strong traction. Interested in pilot expansion plan."},
        )
        Interest.objects.get_or_create(
            listing=listing_2,
            investor=investor_2,
            defaults={"note": "Need clarity on clinic retention and CAC."},
        )

        GroupInterestVote.objects.get_or_create(
            group=group,
            listing=listing_1,
            member=investor_1,
            defaults={"vote": GroupInterestVote.Vote.YES},
        )
        GroupInterestVote.objects.get_or_create(
            group=group,
            listing=listing_1,
            member=investor_2,
            defaults={"vote": GroupInterestVote.Vote.MAYBE},
        )

        FounderUpdatePost.objects.get_or_create(
            listing=listing_1,
            headline_milestone="Signed 3 new wholesale buyer contracts in Bogura",
            defaults={
                "revenue_update": "MRR grew from BDT 3.2 lakh to BDT 4.1 lakh.",
                "user_growth_update": "Farmer app MAU increased by 19% month-on-month.",
                "team_update": "Added one district operations lead.",
                "key_challenge": "Cold-chain support in remote routes still limited.",
                "what_we_need": "Introductions to logistics partners and agri-finance providers.",
                "next_month_goal": "Cross 6,000 active farmers.",
            },
        )
        FounderUpdatePost.objects.get_or_create(
            listing=listing_2,
            headline_milestone="Integrated tele-consultation flow with two clinic partners",
            defaults={
                "revenue_update": "Pre-revenue with pilots.",
                "user_growth_update": "Pilot users increased to 1,200 from 700.",
                "team_update": "Medical advisor onboarded part-time.",
                "key_challenge": "Patient retention beyond first consultation.",
                "what_we_need": "Help with patient education partnerships.",
                "next_month_goal": "Improve second-visit rate by 20%.",
            },
        )

        CommunityPledge.objects.get_or_create(
            listing=listing_1,
            user=investor_2,
            defaults={
                "intended_amount_bdt": Decimal("1500000.00"),
                "acknowledged_non_binding": True,
            },
        )
        CommunityPledge.objects.get_or_create(
            listing=listing_2,
            user=investor_1,
            defaults={
                "intended_amount_bdt": Decimal("800000.00"),
                "acknowledged_non_binding": True,
            },
        )

        self.stdout.write(self.style.SUCCESS("Prototype data seeded successfully."))
        self.stdout.write(
            "Created sample users (password: Pass@1234): founder_rahim, founder_nadia, investor_imran, investor_sadia"
        )
