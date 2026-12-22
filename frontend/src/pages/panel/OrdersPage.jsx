const sampleOrders = [
  { id: '#101', customer: 'María López', total: '$10.000', status: 'Pendiente', date: 'Hoy' },
  { id: '#100', customer: 'Juan Pérez', total: '$18.000', status: 'Confirmado', date: 'Ayer' },
]

export default function OrdersPage() {
  return (
    <div>
      <div className="mb-6">
        <h1 className="mb-1.5 text-[1.6rem] font-bold leading-tight text-ink">Pedidos</h1>
        <p className="text-muted">Revisá y gestioná los pedidos que entran por la tienda.</p>
      </div>

      <section className="rounded-[10px] border border-line bg-white shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr className="bg-gray-50 text-left text-[0.8rem] uppercase tracking-[0.04em] text-muted">
                <th className="border-b border-line px-5 py-3 font-semibold">Pedido</th>
                <th className="border-b border-line px-5 py-3 font-semibold">Cliente</th>
                <th className="border-b border-line px-5 py-3 font-semibold">Total</th>
                <th className="border-b border-line px-5 py-3 font-semibold">Estado</th>
                <th className="border-b border-line px-5 py-3 font-semibold">Fecha</th>
              </tr>
            </thead>
            <tbody>
              {sampleOrders.map((order) => (
                <tr key={order.id} className="hover:bg-gray-50/70">
                  <td className="border-b border-line px-5 py-3.5 text-ink">{order.id}</td>
                  <td className="border-b border-line px-5 py-3.5 text-ink">{order.customer}</td>
                  <td className="border-b border-line px-5 py-3.5 text-ink">{order.total}</td>
                  <td className="border-b border-line px-5 py-3.5">
                    <span
                      className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold ${
                        order.status === 'Pendiente' ? 'bg-amber-50 text-amber-800' : 'bg-green-50 text-green-800'
                      }`}
                    >
                      {order.status}
                    </span>
                  </td>
                  <td className="border-b border-line px-5 py-3.5 text-ink">{order.date}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="m-5 rounded-lg bg-surface-alt px-3.5 py-3 text-[0.82rem] text-muted">
          Vista de ejemplo. Se conectará a <code>/api/v1/pedidos/</code>.
        </p>
      </section>
    </div>
  )
}
