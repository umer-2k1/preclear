import { BrowserRouter, Route, Routes } from 'react-router-dom'

import { AppLayout } from '@/components/layout/AppLayout'
import { CasesPage } from '@/pages/CasesPage'
import { DashboardPage } from '@/pages/DashboardPage'
import { IntegrationsPage } from '@/pages/IntegrationsPage'
import { CasePage } from '@/pages/CasePage'
import { AuditPage } from '@/pages/AuditPage'
import { BrowserPage } from '@/pages/BrowserPage'
import { FollowUpPage } from '@/pages/FollowUpPage'
import { OrderEntryPage } from '@/pages/OrderEntryPage'
import { TourPage } from '@/pages/TourPage'
import { ReviewPage } from '@/pages/ReviewPage'
import { WorkflowPage } from '@/pages/WorkflowPage'
import { LandingPage } from '@/pages/LandingPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route index element={<LandingPage />} />
        <Route element={<AppLayout />}>
          <Route path="dashboard" element={<DashboardPage />} />
          <Route path="tour" element={<TourPage />} />
          <Route path="cases" element={<CasesPage />} />
          <Route path="cases/:id" element={<CasePage />} />
          <Route path="review" element={<ReviewPage />} />
          <Route path="browser" element={<BrowserPage />} />
          <Route path="follow-up" element={<FollowUpPage />} />
          <Route path="ehr" element={<OrderEntryPage />} />
          <Route path="graph" element={<WorkflowPage />} />
          <Route path="audit" element={<AuditPage />} />
          <Route path="integrations" element={<IntegrationsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
