import type { ReactElement } from 'react'

function MonitorIcon() {
  return (
    <svg viewBox="0 0 48 48" className="h-10 w-10" aria-hidden="true">
      <rect x="6" y="8" width="36" height="24" rx="3" fill="none" stroke="currentColor" strokeWidth="2.5" />
      <path d="M18 38h12M24 32v6" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
      <rect x="12" y="14" width="24" height="12" rx="1" fill="currentColor" opacity="0.18" />
    </svg>
  )
}

function GearIcon() {
  return (
    <svg viewBox="0 0 48 48" className="h-10 w-10" aria-hidden="true">
      <circle cx="24" cy="24" r="7" fill="none" stroke="currentColor" strokeWidth="2.5" />
      <path
        d="M24 8v4M24 36v4M8 24h4M36 24h4M12.5 12.5l2.8 2.8M32.7 32.7l2.8 2.8M35.5 12.5l-2.8 2.8M15.3 32.7l-2.8 2.8"
        stroke="currentColor"
        strokeWidth="2.5"
        strokeLinecap="round"
      />
      <text x="24" y="27" textAnchor="middle" fontSize="9" fontWeight="700" fill="currentColor">
        {'</>'}
      </text>
    </svg>
  )
}

function DatabaseIcon() {
  return (
    <svg viewBox="0 0 48 48" className="h-10 w-10" aria-hidden="true">
      <ellipse cx="24" cy="12" rx="14" ry="6" fill="none" stroke="currentColor" strokeWidth="2.5" />
      <path
        d="M10 12v24c0 3.3 6.3 6 14 6s14-2.7 14-6V12"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.5"
      />
      <path d="M10 20c0 3.3 6.3 6 14 6s14-2.7 14-6M10 28c0 3.3 6.3 6 14 6s14-2.7 14-6" fill="none" stroke="currentColor" strokeWidth="2.5" />
    </svg>
  )
}

type LayerCardProps = {
  title: string
  points: string[]
  tone: 'teal' | 'blue' | 'amber'
  icon: ReactElement
  delay: string
}

function LayerCard({ title, points, tone, icon, delay }: LayerCardProps) {
  const tones = {
    teal: {
      wrap: 'border-[var(--color-teal)] bg-[var(--color-teal-soft)] text-[var(--color-teal)]',
      title: 'text-[var(--color-teal)]',
    },
    blue: {
      wrap: 'border-[var(--color-blue)] bg-[var(--color-blue-soft)] text-[var(--color-blue)]',
      title: 'text-[var(--color-blue)]',
    },
    amber: {
      wrap: 'border-[var(--color-amber)] bg-[var(--color-amber-soft)] text-[var(--color-amber)]',
      title: 'text-[var(--color-amber)]',
    },
  }[tone]

  return (
    <article
      className={`animate-draw-in flex h-full min-h-[220px] flex-col rounded-2xl border-[3px] p-5 shadow-[0_8px_0_rgba(26,35,50,0.06)] ${tones.wrap}`}
      style={{ animationDelay: delay }}
    >
      <div className="mb-3 flex items-center gap-3">
        <div className="shrink-0">{icon}</div>
        <h2 className={`font-[family-name:var(--font-display)] text-lg font-semibold leading-tight ${tones.title}`}>
          {title}
        </h2>
      </div>
      <ul className="mt-auto space-y-2 text-sm leading-snug text-[var(--color-ink)]">
        {points.map((point) => (
          <li key={point} className="flex gap-2">
            <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-current opacity-50" />
            <span>{point}</span>
          </li>
        ))}
      </ul>
    </article>
  )
}

function FlowArrows({
  forward,
  backward,
}: {
  forward: string
  backward: string
}) {
  return (
    <div className="animate-draw-in flex w-full flex-col items-center justify-center gap-3 py-2 md:w-28 md:shrink-0 md:py-0" style={{ animationDelay: '0.25s' }}>
      <div className="flex w-full max-w-[220px] flex-col items-center gap-1 md:max-w-none">
        <p className="text-center text-[11px] font-semibold leading-tight text-[var(--color-ink)]">{forward}</p>
        <svg viewBox="0 0 120 18" className="h-4 w-full text-[var(--color-line)]" aria-hidden="true">
          <line x1="4" y1="9" x2="100" y2="9" stroke="currentColor" strokeWidth="2.5" className="animate-dash" />
          <polygon points="100,3 116,9 100,15" fill="currentColor" />
          <circle cx="28" cy="9" r="2.5" fill="currentColor" className="animate-flow-dot" />
        </svg>
      </div>
      <div className="flex w-full max-w-[220px] flex-col items-center gap-1 md:max-w-none">
        <svg viewBox="0 0 120 18" className="h-4 w-full text-[var(--color-line)]" aria-hidden="true">
          <line x1="16" y1="9" x2="116" y2="9" stroke="currentColor" strokeWidth="2.5" className="animate-dash" />
          <polygon points="20,3 4,9 20,15" fill="currentColor" />
          <circle cx="92" cy="9" r="2.5" fill="currentColor" className="animate-flow-dot" style={{ animationDelay: '0.9s' }} />
        </svg>
        <p className="text-center text-[11px] font-semibold leading-tight text-[var(--color-ink)]">{backward}</p>
      </div>
    </div>
  )
}

export default function App() {
  return (
    <main className="mx-auto flex min-h-screen max-w-6xl flex-col px-4 py-8 sm:px-6 lg:px-8">
      <header className="animate-draw-in mb-8 text-center" style={{ animationDelay: '0.05s' }}>
        <p className="mb-2 font-[family-name:var(--font-display)] text-xs font-semibold tracking-[0.2em] text-[var(--color-muted)] uppercase">
          Engineering Logbook Diagram
        </p>
        <h1 className="font-[family-name:var(--font-display)] text-3xl font-bold tracking-tight text-[var(--color-ink)] sm:text-4xl">
          System Architecture Flow Diagram
        </h1>
        <p className="mt-3 text-base text-[var(--color-muted)] sm:text-lg">
          Streamlit Application with Python Backend and SQLite
        </p>
      </header>

      <section
        aria-label="Architecture layers and data flow"
        className="rounded-3xl border border-[var(--color-grid)] bg-white/75 p-4 shadow-[0_20px_50px_rgba(26,35,50,0.08)] backdrop-blur-sm sm:p-6"
      >
        <div className="flex flex-col items-stretch md:flex-row md:items-center md:gap-2">
          <div className="md:min-w-0 md:flex-1">
            <LayerCard
              tone="teal"
              delay="0.1s"
              title="Streamlit (User Interface)"
              icon={<MonitorIcon />}
              points={[
                'Renders widgets, forms, charts',
                'Captures user input',
                'Displays results',
              ]}
            />
          </div>

          <FlowArrows
            forward="User input & requests"
            backward="Processed data & UI updates"
          />

          <div className="md:min-w-0 md:flex-1">
            <LayerCard
              tone="blue"
              delay="0.2s"
              title="Python Backend"
              icon={<GearIcon />}
              points={['Business logic', 'Data processing', 'Request handling']}
            />
          </div>

          <FlowArrows
            forward="SQL write / read queries"
            backward="Query results & records"
          />

          <div className="md:min-w-0 md:flex-1">
            <LayerCard
              tone="amber"
              delay="0.3s"
              title="SQLite Database"
              icon={<DatabaseIcon />}
              points={[
                'Persistent storage',
                'Insert / Update / Query',
                'Retrieve records',
              ]}
            />
          </div>
        </div>

        <footer className="animate-draw-in mt-6 flex flex-wrap items-center justify-center gap-3 border-t border-[var(--color-grid)] pt-4" style={{ animationDelay: '0.45s' }}>
          <div className="inline-flex items-center gap-3 rounded-xl border border-[var(--color-line)]/20 bg-[var(--color-paper)] px-4 py-2 text-sm text-[var(--color-ink)]">
            <svg viewBox="0 0 40 12" className="h-3 w-10 text-[var(--color-line)]" aria-hidden="true">
              <line x1="2" y1="6" x2="28" y2="6" stroke="currentColor" strokeWidth="2.5" />
              <polygon points="28,2 38,6 28,10" fill="currentColor" />
            </svg>
            <span>
              <strong className="font-semibold">Legend:</strong> solid arrows = data flow between UI, backend, and database
            </span>
          </div>
        </footer>
      </section>

      <section className="animate-draw-in mt-8" style={{ animationDelay: '0.55s' }}>
        <h2 className="mb-3 font-[family-name:var(--font-display)] text-sm font-semibold tracking-wide text-[var(--color-muted)] uppercase">
          Static export for logbook
        </h2>
        <figure className="overflow-hidden rounded-2xl border border-[var(--color-grid)] bg-white shadow-sm">
          <img
            src="/streamlit-architecture-diagram.png"
            alt="System architecture flow diagram showing Streamlit UI, Python backend, and SQLite database with labeled data-flow arrows"
            className="block h-auto w-full"
          />
          <figcaption className="border-t border-[var(--color-grid)] px-4 py-3 text-sm text-[var(--color-muted)]">
            Screenshot-ready diagram for pasting into your Excel logbook sheet.
          </figcaption>
        </figure>
      </section>
    </main>
  )
}
