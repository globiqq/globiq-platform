import { useCallback, useEffect, useState } from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import { ThemeProvider } from './context/ThemeContext.jsx'
import RouteLoader from './components/loader/RouteLoader.jsx'
import ScrollIndicator from './components/scroll/ScrollIndicator.jsx'
import { startSmoothScroll, stopSmoothScroll } from './components/scroll/smoothScroll.js'
import SplashScreen from './components/splash/SplashScreen.jsx'
import About from './pages/About.jsx'
import AuthLayout from './pages/auth/AuthLayout.jsx'
import ForgotPassword from './pages/auth/ForgotPassword.jsx'
import ResetPassword from './pages/auth/ResetPassword.jsx'
import SignIn from './pages/auth/SignIn.jsx'
import SignUp from './pages/auth/SignUp.jsx'
import AllSet from './pages/auth/onboarding/AllSet.jsx'
import CompanyCreate from './pages/auth/onboarding/CompanyCreate.jsx'
import CompanyJoin from './pages/auth/onboarding/CompanyJoin.jsx'
import CompanySetup from './pages/auth/onboarding/CompanySetup.jsx'
import CompleteProfile from './pages/auth/onboarding/CompleteProfile.jsx'
import OnboardLayout from './pages/auth/onboarding/OnboardLayout.jsx'
import VerifyEmail from './pages/auth/onboarding/VerifyEmail.jsx'
import BusinessProfile from './pages/BusinessProfile.jsx'
import Sentinel from './pages/dashboard/sentinel/Sentinel.jsx'
import ComingSoon from './pages/dashboard/ComingSoon.jsx'
import DashboardLayout from './pages/dashboard/DashboardLayout.jsx'
import Insights from './pages/dashboard/Insights.jsx'
import MyTasks from './pages/dashboard/MyTasks.jsx'
import Overview from './pages/dashboard/Overview.jsx'
import RecentActivity from './pages/dashboard/RecentActivity.jsx'
import CompanyProfile from './pages/dashboard/search/CompanyProfile.jsx'
import DocOverview from './pages/dashboard/documents/DocOverview.jsx'
import DocProcessing from './pages/dashboard/documents/DocProcessing.jsx'
import DocValidation from './pages/dashboard/documents/DocValidation.jsx'
import MyDocuments from './pages/dashboard/documents/MyDocuments.jsx'
import ReviewHistory from './pages/dashboard/documents/ReviewHistory.jsx'
import ReviewWorkspace from './pages/dashboard/documents/review/ReviewWorkspace.jsx'
import LocalAgent from './pages/dashboard/documents/local/LocalAgent.jsx'
import ExcelAgent from './pages/dashboard/documents/excel/ExcelAgent.jsx'
import ExcelRun from './pages/dashboard/documents/excel/ExcelRun.jsx'
import CaseActivity from './pages/dashboard/workspace/CaseActivity.jsx'
import CaseDocuments from './pages/dashboard/workspace/CaseDocuments.jsx'
import CaseOverview from './pages/dashboard/workspace/CaseOverview.jsx'
import CompanyView from './pages/dashboard/workspace/CompanyView.jsx'
import CreateCase from './pages/dashboard/workspace/CreateCase.jsx'
import EditCase from './pages/dashboard/workspace/EditCase.jsx'
import EditCompany from './pages/dashboard/workspace/EditCompany.jsx'
import TradeCases from './pages/dashboard/workspace/TradeCases.jsx'
import History from './pages/dashboard/notifications/History.jsx'
import Messages from './pages/dashboard/notifications/Messages.jsx'
import NewMessage from './pages/dashboard/notifications/NewMessage.jsx'
import NotificationCenter from './pages/dashboard/notifications/NotificationCenter.jsx'
import NotificationDetail from './pages/dashboard/notifications/NotificationDetail.jsx'
import Preferences from './pages/dashboard/notifications/Preferences.jsx'
import Rules from './pages/dashboard/notifications/Rules.jsx'
import ThreadDetails from './pages/dashboard/notifications/ThreadDetails.jsx'
import AccessRequests from './pages/dashboard/team/AccessRequests.jsx'
import AuditLog from './pages/dashboard/team/AuditLog.jsx'
import EditRole from './pages/dashboard/team/EditRole.jsx'
import InviteMember from './pages/dashboard/team/InviteMember.jsx'
import MemberDetails from './pages/dashboard/team/MemberDetails.jsx'
import RequestDetails from './pages/dashboard/team/RequestDetails.jsx'
import RolesPermissions from './pages/dashboard/team/RolesPermissions.jsx'
import TeamMembers from './pages/dashboard/team/TeamMembers.jsx'
import TeamsPage from './pages/dashboard/team/TeamsPage.jsx'
import ArticleDetails from './pages/dashboard/support/ArticleDetails.jsx'
import ContactSupport from './pages/dashboard/support/ContactSupport.jsx'
import DashHelpCenter from './pages/dashboard/support/HelpCenter.jsx'
import HelpOverview from './pages/dashboard/support/HelpOverview.jsx'
import DashKnowledgeBase from './pages/dashboard/support/KnowledgeBase.jsx'
import MyTickets from './pages/dashboard/support/MyTickets.jsx'
import SettingsGeneral from './pages/dashboard/support/SettingsGeneral.jsx'
import SettingsIntegrations from './pages/dashboard/support/SettingsIntegrations.jsx'
import SettingsLanguage from './pages/dashboard/support/SettingsLanguage.jsx'
import SettingsProfile from './pages/dashboard/support/SettingsProfile.jsx'
import SettingsSecurity from './pages/dashboard/support/SettingsSecurity.jsx'
import SettingsTab from './pages/dashboard/support/SettingsTab.jsx'
import SettingsWorkspace from './pages/dashboard/support/SettingsWorkspace.jsx'
import TicketDetails from './pages/dashboard/support/TicketDetails.jsx'
import CompareSuppliers from './pages/dashboard/search/CompareSuppliers.jsx'
import SearchResults from './pages/dashboard/search/SearchResults.jsx'
import SearchWorkspace from './pages/dashboard/search/SearchWorkspace.jsx'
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

            <Routes>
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

              {/* Dashboard (after sign in): Overview with its four tabs, the other sections follow */}
              <Route path="/dashboard" element={<DashboardLayout />}>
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
            </Routes>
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
