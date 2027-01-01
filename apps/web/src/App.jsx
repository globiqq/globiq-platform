import { lazy, Suspense, useCallback, useEffect, useState } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import { ThemeProvider } from './context/ThemeContext.jsx'
import RouteLoader from './components/loader/RouteLoader.jsx'
import ScrollIndicator from './components/scroll/ScrollIndicator.jsx'
import { startSmoothScroll, stopSmoothScroll } from './components/scroll/smoothScroll.js'
import SplashScreen from './components/splash/SplashScreen.jsx'
import About from './pages/About.jsx'
import BusinessProfile from './pages/BusinessProfile.jsx'
import Contact from './pages/Contact.jsx'
import ExploreTrade from './pages/ExploreTrade.jsx'
import Features from './pages/Features.jsx'
import Guides from './pages/Guides.jsx'
import HelpCenter from './pages/HelpCenter.jsx'
import KnowledgeBase from './pages/KnowledgeBase.jsx'
import { CookiePolicy, PrivacyPolicy, TermsOfService } from './pages/Legal.jsx'
import NotFound from './pages/NotFound.jsx'
import Security from './pages/Security.jsx'
import SolutionDetail from './pages/solutions/SolutionDetail.jsx'
import TradeInsights from './pages/TradeInsights.jsx'
import Home from './pages/Home.jsx'
import HowItWorks from './pages/HowItWorks.jsx'
import Resources from './pages/Resources.jsx'
import Solutions from './pages/Solutions.jsx'

import './styles/public-night.css'
import './styles/public-responsive.css'

const WorkspaceGate = lazy(() => import('./auth/WorkspaceGate.jsx'))
const AuthLayout = lazy(() => import('./pages/auth/AuthLayout.jsx'))
const ForgotPassword = lazy(() => import('./pages/auth/ForgotPassword.jsx'))
const ResetPassword = lazy(() => import('./pages/auth/ResetPassword.jsx'))
const SignIn = lazy(() => import('./pages/auth/SignIn.jsx'))
const SignUp = lazy(() => import('./pages/auth/SignUp.jsx'))
const AllSet = lazy(() => import('./pages/auth/onboarding/AllSet.jsx'))
const CompanyCreate = lazy(() => import('./pages/auth/onboarding/CompanyCreate.jsx'))
const CompanyJoin = lazy(() => import('./pages/auth/onboarding/CompanyJoin.jsx'))
const CompanySetup = lazy(() => import('./pages/auth/onboarding/CompanySetup.jsx'))
const CompleteProfile = lazy(() => import('./pages/auth/onboarding/CompleteProfile.jsx'))
const OnboardLayout = lazy(() => import('./pages/auth/onboarding/OnboardLayout.jsx'))
const VerifyEmail = lazy(() => import('./pages/auth/onboarding/VerifyEmail.jsx'))
const Sentinel = lazy(() => import('./pages/dashboard/sentinel/Sentinel.jsx'))
const ComingSoon = lazy(() => import('./pages/dashboard/ComingSoon.jsx'))
const Insights = lazy(() => import('./pages/dashboard/Insights.jsx'))
const MyTasks = lazy(() => import('./pages/dashboard/MyTasks.jsx'))
const Overview = lazy(() => import('./pages/dashboard/Overview.jsx'))
const RecentActivity = lazy(() => import('./pages/dashboard/RecentActivity.jsx'))
const CompanyProfile = lazy(() => import('./pages/dashboard/search/CompanyProfile.jsx'))
const DocOverview = lazy(() => import('./pages/dashboard/documents/DocOverview.jsx'))
const DocProcessing = lazy(() => import('./pages/dashboard/documents/DocProcessing.jsx'))
const DocValidation = lazy(() => import('./pages/dashboard/documents/DocValidation.jsx'))
const MyDocuments = lazy(() => import('./pages/dashboard/documents/MyDocuments.jsx'))
const ReviewHistory = lazy(() => import('./pages/dashboard/documents/ReviewHistory.jsx'))
const ReviewWorkspace = lazy(() => import('./pages/dashboard/documents/review/ReviewWorkspace.jsx'))
const LocalAgent = lazy(() => import('./pages/dashboard/documents/local/LocalAgent.jsx'))
const ExcelAgent = lazy(() => import('./pages/dashboard/documents/excel/ExcelAgent.jsx'))
const ExcelRun = lazy(() => import('./pages/dashboard/documents/excel/ExcelRun.jsx'))
const CaseActivity = lazy(() => import('./pages/dashboard/workspace/CaseActivity.jsx'))
const CaseDocuments = lazy(() => import('./pages/dashboard/workspace/CaseDocuments.jsx'))
const CaseOverview = lazy(() => import('./pages/dashboard/workspace/CaseOverview.jsx'))
const CompanyView = lazy(() => import('./pages/dashboard/workspace/CompanyView.jsx'))
const CreateCase = lazy(() => import('./pages/dashboard/workspace/CreateCase.jsx'))
const EditCase = lazy(() => import('./pages/dashboard/workspace/EditCase.jsx'))
const EditCompany = lazy(() => import('./pages/dashboard/workspace/EditCompany.jsx'))
const TradeCases = lazy(() => import('./pages/dashboard/workspace/TradeCases.jsx'))
const History = lazy(() => import('./pages/dashboard/notifications/History.jsx'))
const Messages = lazy(() => import('./pages/dashboard/notifications/Messages.jsx'))
const NewMessage = lazy(() => import('./pages/dashboard/notifications/NewMessage.jsx'))
const NotificationCenter = lazy(() => import('./pages/dashboard/notifications/NotificationCenter.jsx'))
const NotificationDetail = lazy(() => import('./pages/dashboard/notifications/NotificationDetail.jsx'))
const Preferences = lazy(() => import('./pages/dashboard/notifications/Preferences.jsx'))
const Rules = lazy(() => import('./pages/dashboard/notifications/Rules.jsx'))
const ThreadDetails = lazy(() => import('./pages/dashboard/notifications/ThreadDetails.jsx'))
const AccessRequests = lazy(() => import('./pages/dashboard/team/AccessRequests.jsx'))
const AuditLog = lazy(() => import('./pages/dashboard/team/AuditLog.jsx'))
const EditRole = lazy(() => import('./pages/dashboard/team/EditRole.jsx'))
const InviteMember = lazy(() => import('./pages/dashboard/team/InviteMember.jsx'))
const MemberDetails = lazy(() => import('./pages/dashboard/team/MemberDetails.jsx'))
const RequestDetails = lazy(() => import('./pages/dashboard/team/RequestDetails.jsx'))
const RolesPermissions = lazy(() => import('./pages/dashboard/team/RolesPermissions.jsx'))
const TeamMembers = lazy(() => import('./pages/dashboard/team/TeamMembers.jsx'))
const TeamsPage = lazy(() => import('./pages/dashboard/team/TeamsPage.jsx'))
const ArticleDetails = lazy(() => import('./pages/dashboard/support/ArticleDetails.jsx'))
const ContactSupport = lazy(() => import('./pages/dashboard/support/ContactSupport.jsx'))
const DashHelpCenter = lazy(() => import('./pages/dashboard/support/HelpCenter.jsx'))
const HelpOverview = lazy(() => import('./pages/dashboard/support/HelpOverview.jsx'))
const DashKnowledgeBase = lazy(() => import('./pages/dashboard/support/KnowledgeBase.jsx'))
const MyTickets = lazy(() => import('./pages/dashboard/support/MyTickets.jsx'))
const SettingsGeneral = lazy(() => import('./pages/dashboard/support/SettingsGeneral.jsx'))
const SettingsIntegrations = lazy(() => import('./pages/dashboard/support/SettingsIntegrations.jsx'))
const SettingsLanguage = lazy(() => import('./pages/dashboard/support/SettingsLanguage.jsx'))
const SettingsProfile = lazy(() => import('./pages/dashboard/support/SettingsProfile.jsx'))
const SettingsSecurity = lazy(() => import('./pages/dashboard/support/SettingsSecurity.jsx'))
const SettingsTab = lazy(() => import('./pages/dashboard/support/SettingsTab.jsx'))
const SettingsWorkspace = lazy(() => import('./pages/dashboard/support/SettingsWorkspace.jsx'))
const TicketDetails = lazy(() => import('./pages/dashboard/support/TicketDetails.jsx'))
const CompareSuppliers = lazy(() => import('./pages/dashboard/search/CompareSuppliers.jsx'))
const SearchResults = lazy(() => import('./pages/dashboard/search/SearchResults.jsx'))
const SearchWorkspace = lazy(() => import('./pages/dashboard/search/SearchWorkspace.jsx'))

const SPLASH_KEY = 'globiq-splash-seen'

// The intro plays once per browser tab.
// Add ?splash=1 to the address to force it again.
function shouldShowSplash() {
  const forced = new URLSearchParams(window.location.search).get('splash') === '1'

  if (forced) {
    return true
  }

  try {
    return sessionStorage.getItem(SPLASH_KEY) !== 'true'
  } catch (error) {
    return true
  }
}

function markSplashSeen() {
  try {
    sessionStorage.setItem(SPLASH_KEY, 'true')
  } catch (error) {
    // Ignore: the intro will simply play again next time.
  }
}

export default function App() {
  // 'splash' -> 'prepared' -> 'leaving' -> 'done'
  // 'prepared': the finished logo is holding still, the app mounts
  // underneath so the fade-out reveals a page that is already drawn.
  const [phase, setPhase] = useState(() => (shouldShowSplash() ? 'splash' : 'done'))

  const handlePrepare = useCallback(
    () => setPhase((current) => (current === 'splash' ? 'prepared' : current)),
    [],
  )

  const handleLeaving = useCallback(() => setPhase('leaving'), [])

  const handleFinish = useCallback(() => {
    markSplashSeen()
    setPhase('done')
  }, [])

  // Smooth scrolling starts when the intro is finished.
  useEffect(() => {
    if (phase !== 'done') {
      return undefined
    }

    startSmoothScroll()

    return () => stopSmoothScroll()
  }, [phase])

  return (
    <BrowserRouter>
      <ThemeProvider>
        {phase !== 'splash' && (
          <>
            <RouteLoader />

            <Suspense fallback={null}><Routes>
              <Route path="/" element={<Home />} />
              <Route path="/solutions" element={<Solutions />} />
              <Route path="/solutions/:slug" element={<SolutionDetail />} />
              <Route path="/security" element={<Security />} />
              <Route path="/features" element={<Features />} />
              <Route path="/how-it-works" element={<HowItWorks />} />
              <Route path="/resources" element={<Resources />} />
              <Route path="/resources/help" element={<HelpCenter />} />
              <Route path="/resources/guides" element={<Guides />} />
              <Route path="/resources/documents" element={<KnowledgeBase />} />
              <Route path="/resources/insights" element={<TradeInsights />} />
              <Route path="/about" element={<About />} />
              <Route path="/contact" element={<Contact />} />
              <Route path="/explore" element={<ExploreTrade />} />
              <Route path="/explore/:slug" element={<BusinessProfile />} />

              {/* Sign in / sign up / password reset: one split screen, with the plane animation between pages */}
              <Route element={<AuthLayout />}>
                <Route path="/sign-in" element={<SignIn />} />
                <Route path="/sign-up" element={<SignUp />} />
                <Route path="/forgot-password" element={<ForgotPassword />} />
                <Route path="/reset-password" element={<ResetPassword />} />
              </Route>

              {/* After sign up: verify the e-mail, set up the company, complete the profile */}
              <Route element={<OnboardLayout />}>
                <Route path="/verify-email" element={<VerifyEmail />} />
                <Route path="/company-setup" element={<CompanySetup />} />
                <Route path="/company/create" element={<CompanyCreate />} />
                <Route path="/company/join" element={<CompanyJoin />} />
                <Route path="/complete-profile" element={<CompleteProfile />} />
                <Route path="/all-set" element={<AllSet />} />
              </Route>

              {/* Dashboard (after sign in). The gate renders none of these pages until the
                  organization context can be verified (see auth/WorkspaceGate.jsx). */}
              <Route path="/dashboard" element={<WorkspaceGate />}>
                <Route index element={<Overview />} />
                <Route path="activity" element={<RecentActivity />} />
                <Route path="tasks" element={<MyTasks />} />
                <Route path="insights" element={<Insights />} />
                <Route path="search" element={<SearchWorkspace />} />
                <Route path="search/results" element={<SearchResults />} />
                <Route path="search/company" element={<CompanyProfile />} />
                <Route path="search/company/:slug" element={<CompanyProfile />} />
                <Route path="search/compare" element={<CompareSuppliers />} />
                <Route path="documents" element={<DocOverview />} />
                <Route path="documents/processing" element={<DocProcessing />} />
                <Route path="documents/validation" element={<DocValidation />} />
                <Route path="documents/library" element={<MyDocuments />} />
                <Route path="documents/history" element={<ReviewHistory />} />
                <Route path="documents/review" element={<ReviewWorkspace />} />
                <Route path="documents/local-agent" element={<LocalAgent />} />
                <Route path="documents/local-agent/excel" element={<ExcelAgent />} />
                <Route path="documents/local-agent/excel/:runId" element={<ExcelRun />} />
                <Route path="workspace" element={<TradeCases />} />
                <Route path="workspace/new" element={<CreateCase />} />
                <Route path="workspace/case" element={<Navigate to="/dashboard/workspace/case/TC-024" replace />} />
                <Route path="workspace/case/:id" element={<CaseOverview />} />
                <Route path="workspace/case/:id/documents" element={<CaseDocuments />} />
                <Route path="workspace/case/:id/activity" element={<CaseActivity />} />
                <Route path="workspace/case/:id/edit" element={<EditCase />} />
                <Route path="workspace/company" element={<CompanyView />} />
                <Route path="workspace/company/edit" element={<EditCompany />} />
                <Route path="notifications" element={<NotificationCenter />} />
                <Route path="notifications/view/:id" element={<NotificationDetail />} />
                <Route path="notifications/messages" element={<Messages />} />
                <Route path="notifications/messages/new" element={<NewMessage />} />
                <Route path="notifications/messages/thread" element={<Navigate to="/dashboard/notifications/messages/thread/t1" replace />} />
                <Route path="notifications/messages/thread/:id" element={<ThreadDetails />} />
                <Route path="notifications/preferences" element={<Preferences />} />
                <Route path="notifications/history" element={<History />} />
                <Route path="notifications/rules" element={<Rules />} />
                <Route path="team" element={<TeamMembers />} />
                <Route path="team/invite" element={<InviteMember />} />
                <Route path="team/member" element={<Navigate to="/dashboard/team/member/m2" replace />} />
                <Route path="team/member/:id" element={<MemberDetails />} />
                <Route path="team/requests" element={<AccessRequests />} />
                <Route path="team/requests/:id" element={<RequestDetails />} />
                <Route path="team/roles" element={<RolesPermissions />} />
                <Route path="team/roles/:id/edit" element={<EditRole />} />
                <Route path="team/teams" element={<TeamsPage />} />
                <Route path="team/audit" element={<AuditLog />} />
                <Route path="settings" element={<SettingsGeneral />} />
                <Route path="settings/profile" element={<SettingsProfile />} />
                <Route path="settings/security" element={<SettingsSecurity />} />
                <Route path="settings/language" element={<SettingsLanguage />} />
                <Route path="settings/workspace" element={<SettingsWorkspace />} />
                <Route path="settings/integrations" element={<SettingsIntegrations />} />
                <Route path="settings/:tab" element={<SettingsTab />} />
                <Route path="help" element={<HelpOverview />} />
                <Route path="help/center" element={<DashHelpCenter />} />
                <Route path="help/knowledge" element={<DashKnowledgeBase />} />
                <Route path="help/article" element={<Navigate to="/dashboard/help/article/lc-compliance" replace />} />
                <Route path="help/article/:slug" element={<ArticleDetails />} />
                <Route path="help/tickets" element={<MyTickets />} />
                <Route path="help/tickets/:id" element={<TicketDetails />} />
                <Route path="help/contact" element={<ContactSupport />} />
                <Route path="sentinelx/*" element={<Sentinel />} />
                <Route path=":section" element={<ComingSoon />} />
              </Route>

              {/* "Get Started" buttons all over the site lead to the sign up page */}
              <Route path="/get-started" element={<Navigate to="/sign-up" replace />} />

              <Route path="/legal/privacy" element={<PrivacyPolicy />} />
              <Route path="/legal/terms" element={<TermsOfService />} />
              <Route path="/legal/cookies" element={<CookiePolicy />} />
              <Route path="*" element={<NotFound />} />
            </Routes></Suspense>
          </>
        )}

        {phase !== 'splash' && <ScrollIndicator />}

        {phase !== 'done' && (
          <SplashScreen
            onPrepare={handlePrepare}
            onLeaving={handleLeaving}
            onFinish={handleFinish}
          />
        )}
      </ThemeProvider>
    </BrowserRouter>
  )
}
