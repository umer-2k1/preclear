import '@fontsource/eb-garamond/500.css'
import '@fontsource/eb-garamond/500-italic.css'

import {
  ArrowRight, CalendarDays, Check, CircleCheck, Clock, FileStack, Globe, KeyRound, PhoneOff, ShieldCheck, UserCheck, Workflow, X,
} from 'lucide-react'
import { Link } from 'react-router-dom'

import { AgentDemo } from '@/components/landing/AgentDemo'
import { AskAI } from '@/components/landing/AskAI'
import { DemoVideo } from '@/components/landing/DemoVideo'
import { YouTubeDemo } from '@/components/landing/YouTubeDemo'
import { ProductShowcase } from '@/components/landing/ProductShowcase'
import {
  AGENT_DOES, ANY_PORTAL, ASSUMPTIONS, COMPARE, HOW, INTEGRATIONS, LINKS, MANUAL_STEPS, METRICS, PAINS, PORTALS, SECTIONS, WHY_CONNECTED,
} from '@/components/landing/content'

const serif = 'font-display font-medium tracking-[-0.015em]'

function Logo({ dark = false }: { dark?: boolean }) {
  return (
    <span className="flex items-center gap-2.5">
      <span className="grid size-8 place-items-center rounded-lg bg-gradient-to-br from-brand to-brand-2 text-white"><ShieldCheck className="size-[18px]" /></span>
      <span className={`text-[17px] font-semibold tracking-tight whitespace-nowrap ${dark ? 'text-white' : 'text-neutral-900'}`}>Preclear <span className="text-brand-2">AI</span></span>
    </span>
  )
}

function BookCall({ className = '', label = 'Book a call' }: { className?: string; label?: string }) {
  return (
    <a href={LINKS.bookCall} data-track="book_call" target="_blank" rel="noopener noreferrer" className={`inline-flex items-center justify-center gap-2 rounded-full border border-neutral-300 bg-white px-5 py-2.5 text-sm font-semibold whitespace-nowrap text-neutral-900 transition hover:border-neutral-400 ${className}`}>
      <CalendarDays className="size-4" />{label}
    </a>
  )
}

function GetStarted({ className = '' }: { className?: string }) {
  return (
    <Link to={LINKS.dashboard} data-track="get_started" className={`inline-flex items-center justify-center gap-2 rounded-full bg-brand px-5 py-2.5 text-sm font-semibold whitespace-nowrap text-white shadow-[0_10px_30px_rgba(15,118,110,.3)] transition hover:bg-[#115e59] ${className}`}>
      Get started<ArrowRight className="size-4" />
    </Link>
  )
}

function Eyebrow({ children }: { children: React.ReactNode }) {
  return <p className="mb-3 text-xs font-semibold tracking-[0.18em] text-brand uppercase">{children}</p>
}

function H2({ children, id }: { children: React.ReactNode; id?: string }) {
  return <h2 id={id} className={`${serif} text-[34px] leading-[1.08] text-neutral-900 sm:text-5xl`}>{children}</h2>
}

function Section({ id, children, className = '' }: { id?: string; children: React.ReactNode; className?: string }) {
  return (
    <section id={id} aria-labelledby={id ? `${id}-title` : undefined} className={`scroll-mt-20 px-5 py-20 sm:px-8 sm:py-28 ${className}`}>
      <div className="mx-auto max-w-6xl">{children}</div>
    </section>
  )
}

function PortalStack() {
  return (
    <div aria-hidden className="relative mx-auto h-[300px] w-full max-w-[420px] sm:h-[340px]">
      {PORTALS.map((p, i) => (
        <div
          key={p.name}
          className="absolute left-1/2 w-[86%] overflow-hidden rounded-xl bg-white text-neutral-800 shadow-[0_24px_60px_-12px_rgba(0,0,0,.55)]"
          style={{ top: `${i * 24}%`, transform: `translateX(-50%) translateX(${(i - 1) * 26}px) rotate(${(i - 1) * 2.5}deg)`, zIndex: i }}
        >
          <div className="flex items-center gap-2 px-3 py-2 text-[11px] font-semibold text-white" style={{ background: p.color }}>
            {p.name}<span className="font-normal opacity-70">Provider portal</span>
          </div>
          <div className="grid grid-cols-2 gap-2 p-3 text-[10px]">
            {[['Member ID', p.member], ['Test', 'MRI, lower back'], ['Patient', 'Maria Alvarez'], ['Diagnosis', 'M54.16']].map(([k, v]) => (
              <div key={k}><div className="text-neutral-400">{k}</div><div className="mt-0.5 rounded border border-neutral-200 px-1.5 py-1 font-medium">{v}</div></div>
            ))}
          </div>
          <div className="flex items-center justify-between border-t border-neutral-100 px-3 py-2 text-[10px]">
            <span className="flex items-center gap-1 font-semibold text-brand"><CircleCheck className="size-3.5" />Filled by Preclear AI</span>
            <span className="rounded bg-neutral-900 px-2 py-0.5 font-semibold text-white">Submit</span>
          </div>
        </div>
      ))}
    </div>
  )
}

export function LandingPage() {
  const maxMin = Math.max(...COMPARE.map((c) => c.manual))
  const manualTotal = COMPARE.reduce((s, c) => s + c.manual, 0)
  const agentTotal = COMPARE.reduce((s, c) => s + c.agent, 0)
  return (
    <div className="min-h-screen bg-[#f6f3ec] text-[15px] text-neutral-800 antialiased">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:top-3 focus:left-3 focus:z-50 focus:rounded focus:bg-white focus:px-3 focus:py-2">Skip to content</a>

      {/* Nav */}
      <header className="sticky top-0 z-40 border-b border-black/5 bg-[#f6f3ec]/85 backdrop-blur">
        <nav aria-label="Main" className="mx-auto flex h-16 max-w-6xl items-center gap-6 px-5 sm:px-8">
          <Link to="/" aria-label="Preclear AI home"><Logo /></Link>
          <ul className="hidden items-center gap-5 text-sm font-medium whitespace-nowrap text-neutral-600 xl:flex">
            {SECTIONS.map((s) => <li key={s.id}><a href={`#${s.id}`} className="hover:text-neutral-900">{s.label}</a></li>)}
          </ul>
          <div className="ml-auto flex items-center gap-2">
            <span className="hidden sm:block"><BookCall /></span>
            <GetStarted />
          </div>
        </nav>
      </header>

      <main id="main">
        {/* Hero */}
        <section aria-label="Introduction" className="relative overflow-hidden px-5 pt-14 pb-20 sm:px-8 sm:pt-20">
          <div aria-hidden className="pointer-events-none absolute -top-40 left-1/2 h-[520px] w-[900px] -translate-x-1/2 rounded-full bg-[#5eead4]/25 blur-[120px]" />
          <div className="relative mx-auto max-w-6xl">
            <div className="mx-auto max-w-4xl text-center">
              <p className="mx-auto mb-6 inline-flex items-center gap-2 rounded-full border border-brand/20 bg-white/70 px-3.5 py-1.5 text-xs font-semibold text-brand">
                <Workflow className="size-3.5" />End-to-end prior authorization, run by AI agents
              </p>
              <h1 className={`${serif} text-[38px] leading-[1.04] text-neutral-900 sm:text-[58px] lg:text-[68px]`}>
                You care for patients.<br /><span className="text-brand italic">The agents handle prior auth.</span>
              </h1>
              <p className="mx-auto mt-6 max-w-2xl text-lg leading-relaxed text-neutral-600">
                From the doctor’s order to the insurer’s answer, Preclear AI runs the whole workflow. It checks the insurance, reads the chart,
                fills any insurer’s website, follows up and books the visit. You only approve before anything is sent.
              </p>
              <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
                <GetStarted className="w-full px-7 py-3 text-base sm:w-auto" />
                <BookCall className="w-full px-7 py-3 text-base sm:w-auto" />
              </div>
              <p className="mt-4 text-xs text-neutral-500">Demo with synthetic patients and fictional insurers.</p>
            </div>
            <div id="demo" className="mx-auto mt-14 max-w-5xl scroll-mt-24"><DemoVideo /></div>
            <div className="mx-auto mt-12 flex max-w-4xl flex-wrap items-center justify-center gap-x-6 gap-y-3 text-sm text-neutral-500">
              <span className="text-xs font-semibold tracking-[0.18em] text-neutral-400 uppercase">Connects to</span>
              {INTEGRATIONS.map((g) => (
                <span key={g.name} className="flex items-center gap-2 font-medium text-neutral-600">
                  <span className="grid size-6 place-items-center rounded-md text-[9px] font-extrabold text-white" style={{ background: g.color }}>{g.mono}</span>{g.name}
                </span>
              ))}
            </div>
          </div>
        </section>

        {/* Problem */}
        <Section id="problem" className="bg-[#0b1714] text-neutral-300">
          <Eyebrow><span className="text-[#5eead4]">The problem</span></Eyebrow>
          <h2 id="problem-title" className={`${serif} max-w-3xl text-[34px] leading-[1.08] text-white sm:text-5xl`}>
            A doctor orders an MRI. <span className="text-[#f87171]">Then the waiting starts.</span>
          </h2>
          <p className="mt-5 max-w-2xl text-lg leading-relaxed text-neutral-400">
            Insurers often need to approve a test before the patient gets it. This is called prior authorization.
            It protects the insurer, but it costs clinics hours of admin work and makes patients wait.
          </p>
          <ul className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {PAINS.map((p) => (
              <li key={p.title} className="rounded-2xl border border-white/10 bg-white/[.04] p-6">
                <div className={`${serif} text-4xl text-white`}>{p.stat}</div>
                <div className="mt-1 text-xs text-neutral-500">{p.statLabel}</div>
                <h3 className="mt-5 font-semibold text-white">{p.title}</h3>
                <p className="mt-1.5 text-sm leading-relaxed text-neutral-400">{p.body}</p>
              </li>
            ))}
          </ul>
          <p className="mt-6 text-xs text-neutral-500">Examples from a typical case in our demo story.</p>
        </Section>

        {/* Manual workflow */}
        <Section>
          <div className="grid gap-12 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:items-start">
            <div className="lg:sticky lg:top-28">
              <Eyebrow>The manual way</Eyebrow>
              <H2 id="manual-title">Twelve steps by hand, <span className="italic">for every order.</span></H2>
              <p className="mt-5 text-lg leading-relaxed text-neutral-600">
                A staff member moves between the chart, the phone, the fax machine and each insurer’s website. The same data is typed again and again.
              </p>
              <ul className="mt-6 space-y-2.5 text-neutral-700">
                {['It takes time from patient care.', 'Small typing errors cause denials.', 'Disconnected systems add days of delay.'].map((t) => (
                  <li key={t} className="flex gap-2.5"><X className="mt-0.5 size-5 shrink-0 text-red-500" />{t}</li>
                ))}
              </ul>
            </div>
            <ol className="grid gap-4 sm:grid-cols-2">
              {MANUAL_STEPS.map((g, gi) => (
                <li key={g.group} className="rounded-2xl border border-[#e7e3d9] bg-white p-6">
                  <h3 className="font-semibold text-neutral-900">{g.group}</h3>
                  <ol className="mt-4 space-y-3">
                    {g.items.map((it, i) => (
                      <li key={it} className="flex items-start gap-3 text-sm text-neutral-600">
                        <span className="grid size-6 shrink-0 place-items-center rounded-full bg-[#f1eee6] text-xs font-semibold text-neutral-500">{gi * 3 + i + 1}</span>{it}
                      </li>
                    ))}
                  </ol>
                </li>
              ))}
            </ol>
          </div>
        </Section>

        {/* Solution: browser agent */}
        <Section id="solution" className="bg-white">
          <div className="mx-auto max-w-3xl text-center">
            <Eyebrow>The heart of the workflow</Eyebrow>
            <H2 id="solution-title">An AI agent that uses the web <span className="text-brand italic">the way your staff do.</span></H2>
            <p className="mt-5 text-lg leading-relaxed text-neutral-600">
              Agents run every step, from the order to the booked visit. The hardest step is the insurer’s website, so a browser agent sits at the center. It signs in, fills the form, attaches the proof and submits. A person approves first.
            </p>
          </div>
          <div className="mx-auto mt-14 max-w-5xl"><AgentDemo /></div>
          <ul className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {AGENT_DOES.map((a, i) => (
              <li key={a.title} className="rounded-2xl border border-[#e7e3d9] bg-[#fbfaf7] p-6">
                <span className="text-sm font-semibold text-brand">0{i + 1}</span>
                <h3 className="mt-3 font-semibold text-neutral-900">{a.title}</h3>
                <p className="mt-1.5 text-sm leading-relaxed text-neutral-600">{a.body}</p>
              </li>
            ))}
          </ul>

          <div className="mt-10 grid overflow-hidden rounded-3xl bg-[#0b1714] text-white lg:grid-cols-2">
            <div className="p-8 sm:p-12">
              <div className="mb-5 inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold text-[#5eead4]"><Globe className="size-3.5" />Works on any insurance portal</div>
              <h3 className={`${serif} text-3xl leading-tight sm:text-4xl`}>If a person can log in and fill it, <span className="text-[#5eead4] italic">the agent can too.</span></h3>
              <ul className="mt-6 space-y-3.5">
                {ANY_PORTAL.map((t) => <li key={t} className="flex gap-3 text-neutral-300"><Check className="mt-0.5 size-5 shrink-0 text-[#5eead4]" />{t}</li>)}
              </ul>
            </div>
            <div className="relative flex items-center overflow-hidden px-6 pt-4 pb-10 sm:px-10 lg:py-12">
              <div aria-hidden className="pointer-events-none absolute top-1/2 left-1/2 size-[420px] -translate-1/2 rounded-full bg-[#14b8a6]/20 blur-[90px]" />
              <PortalStack />
            </div>
          </div>
        </Section>

        {/* How it works */}
        <Section id="how">
          <div className="max-w-3xl">
            <Eyebrow>How it works</Eyebrow>
            <H2 id="how-title">From the doctor’s order to the insurer’s yes.</H2>
            <p className="mt-5 text-lg leading-relaxed text-neutral-600">Seven steps. The agents do the work. People stay in control at the one step that matters.</p>
          </div>
          <ol className="relative mt-14 grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            {HOW.map((h) => {
              const human = h.n === '05'
              return (
                <li key={h.n} className={`rounded-2xl border p-6 ${human ? 'border-brand bg-brand text-white' : 'border-[#e7e3d9] bg-white'}`}>
                  <div className="flex items-center justify-between">
                    <span className={`${serif} text-3xl ${human ? 'text-white' : 'text-brand'}`}>{h.n}</span>
                    {human && <span className="flex items-center gap-1 rounded-full bg-white/20 px-2.5 py-0.5 text-xs font-semibold"><UserCheck className="size-3.5" />You</span>}
                  </div>
                  <h3 className={`mt-4 font-semibold ${human ? 'text-white' : 'text-neutral-900'}`}>{h.title}</h3>
                  <p className={`mt-1.5 text-sm leading-relaxed ${human ? 'text-white/85' : 'text-neutral-600'}`}>{h.body}</p>
                </li>
              )
            })}
            <li className="flex flex-col justify-center rounded-2xl border border-dashed border-[#d9d4c7] p-6">
              <p className="text-sm text-neutral-600">Every step is saved, so you can replay what the agent did and why.</p>
              <Link to={LINKS.dashboard} className="mt-3 inline-flex items-center gap-1.5 text-sm font-semibold text-brand">Open the dashboard<ArrowRight className="size-4" /></Link>
            </li>
          </ol>
        </Section>

        {/* Inside the product */}
        <Section id="product" className="bg-[#efebe1]">
          <div className="mx-auto mb-14 max-w-3xl text-center">
            <Eyebrow>Inside the product</Eyebrow>
            <H2 id="product-title">Watch the agents work <span className="text-brand italic">on real cases.</span></H2>
            <p className="mt-5 text-lg leading-relaxed text-neutral-600">These are real screens from the app, with synthetic patients and fictional insurers. Every action is saved, so you can see what the agents did and why.</p>
          </div>
          <div id="walkthrough" className="mb-16 scroll-mt-24"><YouTubeDemo /></div>
          <ProductShowcase />
          <div className="mt-10 flex justify-center"><GetStarted className="px-7 py-3 text-base" /></div>
        </Section>

        {/* Integrations */}
        <Section id="integrations" className="bg-white">
          <div className="grid gap-12 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
            <div>
              <Eyebrow>Healthcare integrations</Eyebrow>
              <H2 id="integrations-title">Connected to the systems <span className="text-brand italic">clinics already use.</span></H2>
              <p className="mt-5 text-lg leading-relaxed text-neutral-600">
                Prior auth touches many systems: the chart, the insurance check, the insurer and the calendar. When they do not talk to each other, people fill the gaps by hand. We connect them, so the work moves by itself.
              </p>
              <ul className="mt-8 space-y-5">
                {WHY_CONNECTED.map((w) => (
                  <li key={w.title}>
                    <h3 className="font-semibold text-neutral-900">{w.title}</h3>
                    <p className="mt-1 text-sm leading-relaxed text-neutral-600">{w.body}</p>
                  </li>
                ))}
              </ul>
            </div>
            <ul className="grid gap-3 sm:grid-cols-2">
              {INTEGRATIONS.map((g) => (
                <li key={g.name} className="rounded-2xl border border-[#e7e3d9] bg-[#fbfaf7] p-5">
                  <div className="flex items-center gap-3">
                    <span className="grid size-10 shrink-0 place-items-center rounded-xl text-xs font-extrabold text-white" style={{ background: g.color }}>{g.mono}</span>
                    <div className="min-w-0">
                      <h3 className="font-semibold text-neutral-900">{g.name}</h3>
                      <p className="text-xs text-neutral-500">{g.role}</p>
                    </div>
                  </div>
                  <p className="mt-3 text-sm leading-relaxed text-neutral-600">{g.why}</p>
                </li>
              ))}
            </ul>
          </div>
        </Section>

        {/* Impact */}
        <Section id="impact">
          <div className="max-w-3xl">
            <Eyebrow>Impact</Eyebrow>
            <H2 id="impact-title">Hours back every week. <span className="text-brand italic">Days back for patients.</span></H2>
            <p className="mt-5 text-lg leading-relaxed text-neutral-600">What changes for a clinic that sends {ASSUMPTIONS.requestsPerWeek} prior auth requests a week.</p>
          </div>
          <ul className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            {METRICS.map((m) => (
              <li key={m.label} className="rounded-2xl border border-[#e7e3d9] bg-white p-6">
                <div className={`${serif} text-[44px] leading-none text-brand`}>{m.value}</div>
                <h3 className="mt-3 text-sm font-semibold text-neutral-900">{m.label}</h3>
                <p className="mt-1 text-xs leading-relaxed text-neutral-500">{m.note}</p>
              </li>
            ))}
          </ul>

          <div className="mt-6 grid gap-4 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)]">
            <figure className="rounded-2xl border border-[#e7e3d9] bg-white p-6 sm:p-8">
              <figcaption className="flex flex-wrap items-center justify-between gap-3">
                <h3 className="font-semibold text-neutral-900">Staff minutes per request</h3>
                <span className="flex gap-4 text-xs text-neutral-500">
                  <span className="flex items-center gap-1.5"><span className="size-2.5 rounded-sm bg-neutral-300" />By hand</span>
                  <span className="flex items-center gap-1.5"><span className="size-2.5 rounded-sm bg-brand" />With Preclear AI</span>
                </span>
              </figcaption>
              <table className="mt-6 w-full text-sm">
                <caption className="sr-only">Estimated staff minutes per prior auth request, by hand and with Preclear AI</caption>
                <thead className="sr-only"><tr><th>Task</th><th>By hand (min)</th><th>With Preclear AI (min)</th></tr></thead>
                <tbody>
                  {COMPARE.map((c) => (
                    <tr key={c.task} className="align-middle">
                      <th scope="row" className="w-[42%] py-2 pr-4 text-left font-medium text-neutral-700">{c.task}</th>
                      <td className="py-2" colSpan={2}>
                        <div className="flex items-center gap-2"><div className="h-2.5 rounded-full bg-neutral-300" style={{ width: `${(c.manual / maxMin) * 80}%` }} /><span className="text-xs text-neutral-500">{c.manual} min</span></div>
                        <div className="mt-1 flex items-center gap-2"><div className="h-2.5 rounded-full bg-brand" style={{ width: `${Math.max(c.agent, 0.4) / maxMin * 80}%` }} /><span className="text-xs font-semibold text-brand">{c.agent} min</span></div>
                      </td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr className="border-t border-[#eeebe3]">
                    <th scope="row" className="pt-4 text-left font-semibold text-neutral-900">Total</th>
                    <td className="pt-4 text-sm" colSpan={2}><span className="text-neutral-500">{manualTotal} min by hand</span> · <span className="font-semibold text-brand">{agentTotal} min with Preclear AI</span></td>
                  </tr>
                </tfoot>
              </table>
            </figure>
            <div className="grid gap-4">
              <div className="rounded-2xl border border-[#e7e3d9] bg-white p-6">
                <h3 className="mb-4 font-semibold text-neutral-900">Before and after</h3>
                <dl className="grid grid-cols-[minmax(0,1fr)_auto_auto] gap-x-4 gap-y-3 text-sm">
                  <dt className="text-xs text-neutral-400" /><dd className="text-xs text-neutral-400">By hand</dd><dd className="text-xs text-neutral-400">Preclear AI</dd>
                  {[
                    [Clock, 'Time to submit', `${ASSUMPTIONS.manualDaysToSubmit} days`, 'Same day'],
                    [FileStack, 'Steps done by people', `${ASSUMPTIONS.manualSteps}`, `${ASSUMPTIONS.agentSteps}`],
                    [PhoneOff, 'Phone calls', 'Many', 'None'],
                    [KeyRound, 'Logins to remember', '5+', 'Kept by the agent'],
                  ].map(([Icon, label, before, after]) => {
                    const I = Icon as typeof Clock
                    return [
                      <dt key={`${label}-t`} className="flex items-center gap-2 text-neutral-700"><I className="size-4 text-neutral-400" />{label as string}</dt>,
                      <dd key={`${label}-b`} className="text-neutral-500 line-through decoration-neutral-300">{before as string}</dd>,
                      <dd key={`${label}-a`} className="font-semibold text-brand">{after as string}</dd>,
                    ]
                  })}
                </dl>
              </div>
              <aside className="rounded-2xl border border-amber-200 bg-amber-50 p-5 text-xs leading-relaxed text-amber-900">
                <strong>These are illustrative estimates, not measured results.</strong> Assumptions: {ASSUMPTIONS.requestsPerWeek} requests a week, {ASSUMPTIONS.manualMinutes} staff minutes per request by hand, {ASSUMPTIONS.agentMinutes} minutes to review and approve with Preclear AI, {ASSUMPTIONS.manualDaysToSubmit} days from order to submission by hand. We will replace them with numbers from a pilot clinic.
              </aside>
            </div>
          </div>
        </Section>

        {/* Final CTA */}
        <section className="relative overflow-hidden px-5 py-24 sm:px-8 sm:py-32">
          <div aria-hidden className="pointer-events-none absolute top-0 left-1/2 h-[420px] w-[760px] -translate-x-1/2 rounded-full bg-[#5eead4]/30 blur-[110px]" />
          <div className="relative mx-auto max-w-3xl text-center">
            <h2 className={`${serif} text-[38px] leading-[1.05] text-neutral-900 sm:text-6xl`}>Want to automate your <span className="text-brand italic">healthcare workflows?</span></h2>
            <p className="mx-auto mt-5 max-w-xl text-lg text-neutral-600">Hand the busywork to the agents. Book a 30 minute call and we will walk through your prior auth process on your kind of cases.</p>
            <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
              <a href={LINKS.bookCall} data-track="book_call" target="_blank" rel="noopener noreferrer" className="inline-flex w-full items-center justify-center gap-2 rounded-full bg-brand px-7 py-3 text-base font-semibold text-white shadow-[0_10px_30px_rgba(15,118,110,.3)] hover:bg-[#115e59] sm:w-auto"><CalendarDays className="size-5" />Book a call</a>
              <Link to={LINKS.dashboard} className="inline-flex w-full items-center justify-center gap-2 rounded-full border border-neutral-300 bg-white px-7 py-3 text-base font-semibold text-neutral-900 hover:border-neutral-400 sm:w-auto">Get started<ArrowRight className="size-5" /></Link>
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="bg-[#141414] px-5 pt-14 pb-10 text-neutral-400 sm:px-8">
        <div className="mx-auto max-w-6xl">
          <div className="grid gap-10 md:grid-cols-[minmax(0,2fr)_minmax(0,1fr)_minmax(0,1fr)]">
            <div>
              <Logo dark />
              <p className="mt-4 max-w-sm text-sm leading-relaxed">End-to-end prior authorization, run by AI agents. Its browser agent works on any insurance portal. Built by Muhammad Umer.</p>
            </div>
            <nav aria-label="Product">
              <h3 className="mb-3 text-sm font-semibold text-white">Product</h3>
              <ul className="space-y-2 text-sm">
                {SECTIONS.map((s) => <li key={s.id}><a href={`#${s.id}`} className="hover:text-white">{s.label}</a></li>)}
                <li><Link to={LINKS.dashboard} className="hover:text-white">Dashboard</Link></li>
                <li><a href="/llms.txt" className="hover:text-white">llms.txt</a></li>
              </ul>
            </nav>
            <nav aria-label="Builder">
              <h3 className="mb-3 text-sm font-semibold text-white">Builder</h3>
              <ul className="space-y-2 text-sm">
                <li><a href={LINKS.github} target="_blank" rel="noopener noreferrer me" className="hover:text-white">GitHub</a></li>
                <li><a href={LINKS.portfolio} target="_blank" rel="noopener noreferrer me" className="hover:text-white">Portfolio</a></li>
                <li><a href={LINKS.linkedin} target="_blank" rel="noopener noreferrer me" className="hover:text-white">LinkedIn</a></li>
                <li><a href={LINKS.bookCall} data-track="book_call" target="_blank" rel="noopener noreferrer" className="hover:text-white">Book a call</a></li>
              </ul>
            </nav>
          </div>
          <div className="mt-12 flex flex-col gap-6 border-t border-white/10 pt-8 md:flex-row md:items-center md:justify-between">
            <p className="text-xs text-neutral-500">© 2026 Preclear AI. Demo with synthetic data and fictional insurers.</p>
            <AskAI />
          </div>
        </div>
      </footer>
    </div>
  )
}
