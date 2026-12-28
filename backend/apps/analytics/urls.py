from django.urls import path

from apps.analytics.views import (
    DashboardOverviewView,
    ExportReportView,
    PredictiveInsightsView,
    PublicPlatformStatsView,
)

urlpatterns = [
    path("analytics/overview/", DashboardOverviewView.as_view(), name="analytics-overview"),
    path("analytics/predictive/", PredictiveInsightsView.as_view(), name="analytics-predictive"),
    path("analytics/export/<str:fmt>/", ExportReportView.as_view(), name="analytics-export"),
    path("public/stats/", PublicPlatformStatsView.as_view(), name="public-stats"),
]
