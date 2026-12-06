import { BrowserRouter, Route, Routes } from 'react-router-dom'

import { AppLayout } from '@/components/layout/AppLayout'
import { CasesPage } from '@/pages/CasesPage'
import { DashboardPage } from '@/pages/DashboardPage'
import { IntegrationsPage } from '@/pages/IntegrationsPage'
import { Placeholder } from '@/pages/Placeholder'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="tour" element={<Placeholder title="Product tour" spec="SPEC-010" note="Feature overview." />} />
          <Route path="cases" element={<CasesPage />} />
          <Route path="cases/:id" element={<Placeholder title="Case" spec="SPEC-006" note="Agent thread and artifacts." />} />
          <Route path="review" element={<Placeholder title="Review queue" spec="SPEC-008" note="Human approval gates." />} />
          <Route path="browser" element={<Placeholder title="Browser sessions" spec="SPEC-008" note="Live payer portal runs." />} />
          <Route path="follow-up" element={<Placeholder title="Payer follow-up" spec="SPEC-009" note="Pended, info requests, decisions." />} />
          <Route path="graph" element={<Placeholder title="Workflow graph" spec="SPEC-006" note="LangGraph state machine." />} />
          <Route path="audit" element={<Placeholder title="Audit replay" spec="SPEC-010" note="Every event, replayable." />} />
          <Route path="integrations" element={<IntegrationsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
