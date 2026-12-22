const sampleCustomers = [
  { name: 'María López', email: 'maria@email.com', orders: 2 },
  { name: 'Juan Pérez', email: 'juan@email.com', orders: 1 },
]

export default function CustomersPage() {
  return (
    <div>
      <div className="mb-6">
        <h1 className="mb-1.5 text-[1.6rem] font-bold leading-tight text-ink">Clientes</h1>
        <p className="text-muted">Personas que compraron en tu tienda.</p>
      </div>

      <section className="rounded-[10px] border border-line bg-white shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr className="bg-gray-50 text-left text-[0.8rem] uppercase tracking-[0.04em] text-muted">
                <th className="border-b border-line px-5 py-3 font-semibold">Nombre</th>
                <th className="border-b border-line px-5 py-3 font-semibold">Email</th>
                <th className="border-b border-line px-5 py-3 font-semibold">Pedidos</th>
              </tr>
            </thead>
            <tbody>
              {sampleCustomers.map((customer) => (
                <tr key={customer.email} className="hover:bg-gray-50/70">
                  <td className="border-b border-line px-5 py-3.5 text-ink">{customer.name}</td>
                  <td className="border-b border-line px-5 py-3.5 text-ink">{customer.email}</td>
                  <td className="border-b border-line px-5 py-3.5 text-ink">{customer.orders}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="m-5 rounded-lg bg-surface-alt px-3.5 py-3 text-[0.82rem] text-muted">
          Vista de ejemplo. Los datos vendrán de la API de clientes.
        </p>
      </section>
    </div>
  )
}
