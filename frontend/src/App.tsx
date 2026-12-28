import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MotionConfig } from "framer-motion";
import { ErrorBoundary } from "@/components/ui/ErrorBoundary";
import { AuthProvider, useAuth } from "@/contexts/AuthContext";
import { ThemeProvider } from "@/contexts/ThemeContext";
import { AppLayout } from "@/layouts/AppLayout";
import { LandingPage } from "@/pages/LandingPage";
import { ForgotPasswordPage, LoginPage, RegisterPage } from "@/pages/AuthPages";
import { PublicReportPage, PublicTrackPage } from "@/pages/PublicPortalPages";
import { OverviewDashboard } from "@/pages/OverviewDashboard";
import { RoadsPage } from "@/pages/RoadsPage";
import { DetectionStudioPage } from "@/pages/DetectionStudioPage";
import { SeverityPage } from "@/pages/SeverityPage";
import { MapIntelligencePage } from "@/pages/MapIntelligencePage";
import { InspectionsPage } from "@/pages/InspectionsPage";
import { MaintenancePage } from "@/pages/MaintenancePage";
import { PredictivePage } from "@/pages/PredictivePage";
import { ComplaintsPage } from "@/pages/ComplaintsPage";
import { AnalyticsPage } from "@/pages/AnalyticsPage";
import { ModelStudioPage } from "@/pages/ModelStudioPage";
import { AuditPage, NotificationsPage, SettingsPage, UsersPage } from "@/pages/AdminPages";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { staleTime: 20_000, retry: 1, refetchOnWindowFocus: false },
  },
});

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#F5F2E9] text-[#102B20] font-editorial text-2xl">
        Loading RoadEye Console...
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
};

export const App: React.FC = () => (
  <MotionConfig reducedMotion="user">
    <ThemeProvider>
      <QueryClientProvider client={queryClient}>
        <AuthProvider>
          <BrowserRouter>
            <a
              href="#main-content"
              className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-[200] focus:px-4 focus:py-2 focus:rounded-full focus:bg-[#102B20] focus:text-[#F5F2E9] focus:text-xs"
            >
              Skip to main content
            </a>
            <ErrorBoundary>
              <Routes>
              {/* Public Marketing & Citizen Portal */}
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/forgot-password" element={<ForgotPasswordPage />} />
              <Route path="/report" element={<PublicReportPage />} />
              <Route path="/track" element={<PublicTrackPage />} />

              {/* Authenticated Enterprise Workspace */}
              <Route
                path="/app"
                element={
                  <ProtectedRoute>
                    <AppLayout />
                  </ProtectedRoute>
                }
              >
                <Route index element={<OverviewDashboard />} />
                <Route path="roads" element={<RoadsPage />} />
                <Route path="detection" element={<DetectionStudioPage />} />
                <Route path="severity" element={<SeverityPage />} />
                <Route path="map" element={<MapIntelligencePage />} />
                <Route path="inspections" element={<InspectionsPage />} />
                <Route path="maintenance" element={<MaintenancePage />} />
                <Route path="predictive" element={<PredictivePage />} />
                <Route path="complaints" element={<ComplaintsPage />} />
                <Route path="analytics" element={<AnalyticsPage />} />
                <Route path="models" element={<ModelStudioPage />} />
                <Route path="notifications" element={<NotificationsPage />} />
                <Route path="users" element={<UsersPage />} />
                <Route path="audit" element={<AuditPage />} />
                <Route path="settings" element={<SettingsPage />} />
              </Route>

              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
            </ErrorBoundary>
          </BrowserRouter>
        </AuthProvider>
      </QueryClientProvider>
    </ThemeProvider>
  </MotionConfig>
);

export default App;
