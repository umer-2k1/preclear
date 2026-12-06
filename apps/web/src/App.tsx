import { BrowserRouter, Route, Routes } from 'react-router-dom'

import { AppLayout } from '@/components/layout/AppLayout'
import { IntegrationsPage } from '@/pages/IntegrationsPage'
import { Placeholder } from '@/pages/Placeholder'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route index element={<Placeholder title="Dashboard" spec="SPEC-003" note="KPIs, case table, live agent activity." />} />
          <Route path="tour" element={<Placeholder title="Product tour" spec="SPEC-010" note="Feature overview." />} />
          <Route path="cases" element={<Placeholder title="Cases" spec="SPEC-003" note="All prior auth cases." />} />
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
