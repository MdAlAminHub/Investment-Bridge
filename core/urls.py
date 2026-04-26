from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    CommunityPledgeViewSet,
    ComplianceDocumentViewSet,
    DocumentAccessRequestViewSet,
    FounderUpdatePostViewSet,
    GroupInterestVoteViewSet,
    InterestViewSet,
    InvestorGroupViewSet,
    InvestorProfileViewSet,
    RegisterAPIView,
    ReviewLogViewSet,
    SectorTagViewSet,
    StartupListingViewSet,
)

router = DefaultRouter()
router.register("listings", StartupListingViewSet, basename="listing")
router.register("investor-profiles", InvestorProfileViewSet, basename="investor-profile")
router.register("review-logs", ReviewLogViewSet, basename="review-log")
router.register("documents", ComplianceDocumentViewSet, basename="document")
router.register("document-requests", DocumentAccessRequestViewSet, basename="document-request")
router.register("investor-groups", InvestorGroupViewSet, basename="investor-group")
router.register("interests", InterestViewSet, basename="interest")
router.register("group-votes", GroupInterestVoteViewSet, basename="group-vote")
router.register("founder-updates", FounderUpdatePostViewSet, basename="founder-update")
router.register("pledges", CommunityPledgeViewSet, basename="pledge")
router.register("sector-tags", SectorTagViewSet, basename="sector-tag")

urlpatterns = [
    path("auth/register/", RegisterAPIView.as_view(), name="register"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include(router.urls)),
]
