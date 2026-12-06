import { BrowserRouter, Route, Routes } from 'react-router-dom'

import { AppLayout } from '@/components/layout/AppLayout'
import { CasesPage } from '@/pages/CasesPage'
import { DashboardPage } from '@/pages/DashboardPage'
import { IntegrationsPage } from '@/pages/IntegrationsPage'
import { CasePage } from '@/pages/CasePage'
import { FollowUpPage } from '@/pages/FollowUpPage'
import { Placeholder } from '@/pages/Placeholder'
import { ReviewPage } from '@/pages/ReviewPage'
import { WorkflowPage } from '@/pages/WorkflowPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="tour" element={<Placeholder title="Product tour" spec="SPEC-010" note="Feature overview." />} />
          <Route path="cases" element={<CasesPage />} />
          <Route path="cases/:id" element={<CasePage />} />
          <Route path="review" element={<ReviewPage />} />
          <Route path="browser" element={<Placeholder title="Browser sessions" spec="SPEC-008" note="Live payer portal runs." />} />
          <Route path="follow-up" element={<FollowUpPage />} />
          <Route path="graph" element={<WorkflowPage />} />
          <Route path="audit" element={<Placeholder title="Audit replay" spec="SPEC-010" note="Every event, replayable." />} />
          <Route path="integrations" element={<IntegrationsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
