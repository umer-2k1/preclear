// All landing page copy and numbers in one place (SPEC-016).
// Impact numbers are illustrative estimates (D-030). Change ASSUMPTIONS and the math follows.

export const LINKS = {
  bookCall: 'https://cal.com/muhammad-umer-cla9p1/30min',
  github: 'https://github.com/umer-2k1',
  portfolio: 'https://umer2k1.com',
  linkedin: 'https://www.linkedin.com/in/mumer2001/',
  dashboard: '/dashboard',
}

export const SECTIONS = [
  { id: 'demo', label: 'Demo' },
  { id: 'problem', label: 'Problem' },
  { id: 'solution', label: 'Browser agent' },
  { id: 'product', label: 'Product' },
  { id: 'integrations', label: 'Integrations' },
  { id: 'impact', label: 'Impact' },
]

/** Real screens from the app, captured with the full-story demo data (synthetic). */
export const SCREENS = [
  {
    id: 'dashboard', tab: 'Dashboard', img: '/media/app-dashboard.webp',
    title: 'Every request in one place',
    body: 'See which cases need you, which the agents are working on, and what each insurer said.',
    alt: 'Preclear AI dashboard with counts for cases that need approval, approved and missing records, and a list of 8 cases',
  },
  {
    id: 'case', tab: 'Case timeline', img: '/media/app-case.webp',
    title: 'What the agents did, step by step',
    body: 'Each case shows the insurance check, the chart facts quoted word for word, and the request the agents built.',
    alt: 'A case page with a progress bar from order to booked, and a timeline of what each agent did',
  },
  {
    id: 'browser', tab: 'Browser agent', img: '/media/app-browser-agent.webp',
    title: 'The agent fills the insurer website',
    body: 'It signs in, types each field and saves a screenshot of every step. You can replay the whole run.',
    alt: 'The browser agent replay: an insurer prior authorization form filled in, with the list of typed fields beside it',
  },
  {
    id: 'answers', tab: 'Insurer answers', img: '/media/app-insurer-answers.webp',
    title: 'Answers, replies and appeals',
    body: 'Approvals, requests for more info and denials come back here. An agent drafts the reply or the appeal for you to approve.',
    alt: 'A list of insurer answers: approved, more info requested and denied, each with a reference number',
  },
]

export const PORTALS = [
  { name: 'Northwind Health', color: '#1e3a8a', member: 'NWH-448120' },
  { name: 'Lakeshore HMO', color: '#9a3412', member: 'LKS-209311' },
  { name: 'Summit Choice', color: '#6d28d9', member: 'SMT-775046' },
]

export const PAINS = [
  { title: 'Phone calls on hold', body: 'Staff call the insurer to ask if a test needs approval, then wait on hold.', stat: '47 min', statLabel: 'on hold, in one call' },
  { title: 'Faxes and paperwork', body: 'Chart notes are printed, scanned and faxed. Pages get lost, so they are sent again.', stat: '11 pages', statLabel: 'faxed for one MRI' },
  { title: 'A different website for each insurer', body: 'Each insurer has its own website, its own login and its own form.', stat: '5+ logins', statLabel: 'for one clinic' },
  { title: 'Denials for missing papers', body: 'If one record is missing, the request comes back. The patient waits more days.', stat: 'Day 14', statLabel: 'still waiting' },
]

export const MANUAL_STEPS = [
  { group: 'Repetitive admin work', items: ['Read the doctor’s order', 'Look up the patient’s insurance', 'Call to ask if approval is needed'] },
  { group: 'Switching between systems', items: ['Open the clinic chart system', 'Open the insurer’s website', 'Find the right form for this test'] },
  { group: 'Typing the same data again', items: ['Copy the patient details by hand', 'Copy diagnosis and test codes', 'Attach the chart notes one by one'] },
  { group: 'Waiting and chasing', items: ['Fax what the website does not take', 'Call back to check the status', 'Send missing records again'] },
]

export const AGENT_DOES = [
  { title: 'Opens the insurer’s website', body: 'It signs in with the clinic’s own login, like a staff member would.' },
  { title: 'Fills the form for you', body: 'It finds each field by its label and types the right value from the chart.' },
  { title: 'Uploads the proof', body: 'It attaches the notes that show the insurer’s rules are met.' },
  { title: 'Submits and follows up', body: 'After a person approves, it submits, saves the reference number and checks for an answer.' },
]

export const ANY_PORTAL = [
  'No special connection from the insurer is needed. If a person can log in and fill the form, the agent can too.',
  'It reads each page by what the fields say ("Member ID", "Date of birth"), not by fixed screen positions.',
  'A new insurer is a new login, not a new software project.',
  'You see every step live, with a screenshot of each page it fills.',
]

export const HOW = [
  { n: '01', title: 'An order comes in', body: 'A doctor orders a test in the clinic system. Preclear AI opens a case at once.' },
  { n: '02', title: 'It checks the insurance', body: 'Is the plan active? Does this insurer need approval for this test? If not, the case closes.' },
  { n: '03', title: 'It reads the chart', body: 'It finds the notes that prove each insurer rule, and quotes them word for word.' },
  { n: '04', title: 'It finds what is missing', body: 'If a record is missing, it asks the clinic for it, before the insurer can say no.' },
  { n: '05', title: 'A person approves', body: 'Nothing is sent until a staff member checks it and clicks Approve.' },
  { n: '06', title: 'The agent submits', body: 'It sends the request electronically, or fills the insurer’s website with the browser agent.' },
  { n: '07', title: 'It follows up', body: 'It answers insurer questions, drafts appeals, and books the visit when approved.' },
]

export const INTEGRATIONS = [
  { mono: 'E', color: '#c8102e', name: 'Epic', role: 'Orders and patient charts', why: 'Most hospitals keep their orders and charts here. Preclear AI reads them, so nobody copies data by hand.' },
  { mono: 'S', color: '#18181b', name: 'Stedi', role: 'Insurance checks', why: 'Confirms in seconds that the plan is active and if the test needs approval. No phone call.' },
  { mono: 'N', color: '#1e3a8a', name: 'Insurer websites', role: 'Filled by the browser agent', why: 'Works with any insurer that has a website, also the ones with no electronic connection.' },
  { mono: '278', color: '#0f766e', name: 'Electronic prior auth', role: 'The industry standard request', why: 'For insurers that accept it, the request goes straight from system to system.' },
  { mono: 'PDF', color: '#64748b', name: 'Faxes and PDFs', role: 'Outside records', why: 'Records from other clinics are read and added to the case, not retyped.' },
  { mono: 'CAL', color: '#dc2626', name: 'Clinic calendar', role: 'Booking the visit', why: 'When the insurer says yes, the visit is booked for the patient.' },
]

export const WHY_CONNECTED = [
  { title: 'One flow, not five tabs', body: 'The order, the insurance check, the chart, the insurer and the calendar are linked in one case.' },
  { title: 'Data moves by itself', body: 'Information goes from one system to the next with no copy and paste, so there are fewer mistakes.' },
  { title: 'Proof stays attached', body: 'Each claim in the request points to the chart note it came from.' },
]

// Illustrative estimate, not measured results.
export const ASSUMPTIONS = {
  requestsPerWeek: 25,
  manualMinutes: 45,
  agentMinutes: 5, // staff time to review and approve
  manualSteps: 12,
  agentSteps: 2,
  manualDaysToSubmit: 3,
  agentDaysToSubmit: 0.5,
}

const a = ASSUMPTIONS
export const METRICS = [
  { value: `${a.manualMinutes - a.agentMinutes} min`, label: 'Staff time saved per request', note: `${a.manualMinutes} min by hand, about ${a.agentMinutes} min to review` },
  { value: `~${Math.round(((a.manualMinutes - a.agentMinutes) * a.requestsPerWeek) / 60)} hrs`, label: 'Saved every week', note: `At ${a.requestsPerWeek} requests a week` },
  { value: `${a.manualSteps - a.agentSteps} of ${a.manualSteps}`, label: 'Manual steps removed', note: 'People only review and approve' },
  { value: `${Math.round((1 - a.agentMinutes / a.manualMinutes) * 100)}%`, label: 'Less hands-on time', note: 'For each prior auth request' },
  { value: `~${a.manualDaysToSubmit - a.agentDaysToSubmit} days`, label: 'Faster to submit', note: 'Same day, not days of back and forth' },
]

export const COMPARE = [
  { task: 'Check insurance and rules', manual: 10, agent: 0 },
  { task: 'Find and attach chart notes', manual: 15, agent: 0 },
  { task: 'Fill the insurer’s form', manual: 12, agent: 0 },
  { task: 'Calls and status checks', manual: 8, agent: 0 },
  { task: 'Review and approve', manual: 0, agent: 5 },
]
