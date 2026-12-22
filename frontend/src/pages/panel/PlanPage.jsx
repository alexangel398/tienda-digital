export default function PlanPage() {
  return (
    <div>
      <div className="mb-6">
        <h1 className="mb-1.5 text-[1.6rem] font-bold leading-tight text-ink">Mi plan</h1>
        <p className="text-muted">Estado de tu suscripción y período de prueba.</p>
      </div>

      <section className="flex flex-wrap items-start justify-between gap-6 rounded-[10px] border border-line bg-white p-6 shadow-sm">
        <div>
          <p className="mb-1 text-[0.82rem] font-medium uppercase tracking-[0.05em] text-muted">Plan actual</p>
          <h2 className="mb-1.5 text-2xl font-bold text-ink">Prueba gratuita</h2>
          <p className="text-sm text-muted">30 días para probar la plataforma con tu tienda.</p>
        </div>
        <div className="flex flex-col items-start gap-3">
          <span className="inline-flex items-center rounded-full bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-800">
            30 días restantes
          </span>
          <button
            type="button"
            className="inline-flex items-center justify-center rounded-lg bg-brand px-5 py-3 text-[0.95rem] font-semibold text-white transition hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-65"
            disabled
          >
            Pagar con Mercado Pago
          </button>
          <p className="text-[0.82rem] text-muted">El pago se integrará en la etapa 6.</p>
        </div>
      </section>
    </div>
  )
}
