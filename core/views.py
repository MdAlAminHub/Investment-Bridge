from django.contrib.auth import get_user_model
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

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
from .permissions import IsAdminOrReadOnly
from .serializers import (
    CommunityPledgeSerializer,
    ComplianceDocumentSerializer,
    DocumentAccessRequestSerializer,
    FounderUpdatePostSerializer,
    GroupInterestVoteSerializer,
    InterestSerializer,
    InvestorGroupSerializer,
    InvestorProfileSerializer,
    RegisterSerializer,
    ReviewLogSerializer,
    SectorTagSerializer,
    StartupListingSerializer,
    UserSerializer,
)

User = get_user_model()


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class StartupListingViewSet(viewsets.ModelViewSet):
    queryset = StartupListing.objects.select_related("founder").prefetch_related("sector_tags").all()
    serializer_class = StartupListingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_filter = self.request.query_params.get("review_status")
        stage = self.request.query_params.get("stage")
        sector = self.request.query_params.get("sector")
        if status_filter:
            queryset = queryset.filter(review_status=status_filter)
        if stage:
            queryset = queryset.filter(stage=stage)
        if sector:
            queryset = queryset.filter(sector_tags__id=sector)
        return queryset.distinct()

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def set_review_status(self, request, pk=None):
        if not request.user.is_staff:
            return Response({"detail": "Only admin can update review status."}, status=403)
        listing = self.get_object()
        new_status = request.data.get("status")
        note = request.data.get("note", "")
        valid_statuses = [choice[0] for choice in StartupListing.ReviewStatus.choices]
        if new_status not in valid_statuses:
            return Response({"detail": "Invalid review status."}, status=400)
        listing.review_status = new_status
        listing.save(update_fields=["review_status", "updated_at"])
        ReviewLog.objects.create(listing=listing, status=new_status, note=note, updated_by=request.user)
        return Response(self.get_serializer(listing).data)


class InvestorProfileViewSet(viewsets.ModelViewSet):
    serializer_class = InvestorProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return InvestorProfile.objects.all()
        return InvestorProfile.objects.filter(user=self.request.user)


class ReviewLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ReviewLog.objects.select_related("listing", "updated_by").all()
    serializer_class = ReviewLogSerializer
    permission_classes = [IsAuthenticated]


class ComplianceDocumentViewSet(viewsets.ModelViewSet):
    queryset = ComplianceDocument.objects.select_related("listing").all()
    serializer_class = ComplianceDocumentSerializer
    permission_classes = [IsAuthenticated]


class DocumentAccessRequestViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentAccessRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return DocumentAccessRequest.objects.all()
        return DocumentAccessRequest.objects.filter(investor=self.request.user)


class InvestorGroupViewSet(viewsets.ModelViewSet):
    queryset = InvestorGroup.objects.prefetch_related("members").all()
    serializer_class = InvestorGroupSerializer
    permission_classes = [IsAuthenticated]


class InterestViewSet(viewsets.ModelViewSet):
    serializer_class = InterestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Interest.objects.all()
        return Interest.objects.filter(investor=self.request.user)


class GroupInterestVoteViewSet(viewsets.ModelViewSet):
    serializer_class = GroupInterestVoteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return GroupInterestVote.objects.all()
        return GroupInterestVote.objects.filter(member=self.request.user)


class FounderUpdatePostViewSet(viewsets.ModelViewSet):
    queryset = FounderUpdatePost.objects.select_related("listing").all()
    serializer_class = FounderUpdatePostSerializer
    permission_classes = [IsAuthenticated]


class CommunityPledgeViewSet(viewsets.ModelViewSet):
    serializer_class = CommunityPledgeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CommunityPledge.objects.select_related("listing", "user").all()


class SectorTagViewSet(viewsets.ModelViewSet):
    queryset = SectorTag.objects.all()
    serializer_class = SectorTagSerializer
    permission_classes = [IsAdminOrReadOnly]
