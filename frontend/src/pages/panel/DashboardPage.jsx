const stats = [
  { label: 'Pedidos hoy', value: '0', note: 'Esperando primeros pedidos' },
  { label: 'Productos activos', value: '0', note: 'Cargá tu catálogo' },
  { label: 'Días de prueba', value: '30', note: 'Plan de prueba activo' },
]

export default function DashboardPage() {
  return (
    <div>
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="mb-1.5 text-[1.6rem] font-bold leading-tight text-ink">Inicio</h1>
          <p className="text-muted">Resumen de tu tienda.</p>
        </div>
        <span className="inline-flex items-center rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-800">
          Prueba: 30 días restantes
        </span>
      </div>

      <div className="mb-6 grid gap-4 md:grid-cols-3">
        {stats.map((stat) => (
          <article key={stat.label} className="rounded-[10px] border border-line bg-white p-5 shadow-sm">
            <p className="mb-1.5 text-sm text-muted">{stat.label}</p>
            <p className="mb-1.5 text-[1.9rem] font-bold leading-none text-ink">{stat.value}</p>
            <p className="text-[0.82rem] text-muted">{stat.note}</p>
          </article>
        ))}
      </div>

      <section className="rounded-[10px] border border-line bg-white shadow-sm">
        <div className="border-b border-line px-5 py-4">
          <h2 className="text-base font-semibold text-ink">Pedidos recientes</h2>
        </div>
        <div className="px-5 py-10 text-center">
          <p className="mb-1 font-semibold text-ink">Todavía no hay pedidos</p>
          <p className="text-sm text-muted">Cuando un cliente haga un pedido desde tu tienda, va a aparecer acá.</p>
        </div>
      </section>
    </div>
  )
}
