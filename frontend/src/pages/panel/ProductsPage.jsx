const sampleProducts = [
  { name: 'Remera básica', price: '$5.000', stock: 20, status: 'Activo' },
  { name: 'Pantalón jean', price: '$18.000', stock: 12, status: 'Activo' },
  { name: 'Campera', price: '$35.000', stock: 0, status: 'Sin stock' },
]

export default function ProductsPage() {
  return (
    <div>
      <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="mb-1.5 text-[1.6rem] font-bold leading-tight text-ink">Productos</h1>
          <p className="text-muted">Cargá y administrá el catálogo de tu tienda.</p>
        </div>
        <button
          type="button"
          className="inline-flex items-center justify-center rounded-lg bg-brand px-5 py-3 text-[0.95rem] font-semibold text-white transition hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-65"
          disabled
        >
          + Nuevo producto
        </button>
      </div>

      <section className="rounded-[10px] border border-line bg-white shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr className="bg-gray-50 text-left text-[0.8rem] uppercase tracking-[0.04em] text-muted">
                <th className="border-b border-line px-5 py-3 font-semibold">Producto</th>
                <th className="border-b border-line px-5 py-3 font-semibold">Precio</th>
                <th className="border-b border-line px-5 py-3 font-semibold">Stock</th>
                <th className="border-b border-line px-5 py-3 font-semibold">Estado</th>
              </tr>
            </thead>
            <tbody>
              {sampleProducts.map((product) => (
                <tr key={product.name} className="hover:bg-gray-50/70">
                  <td className="border-b border-line px-5 py-3.5 text-ink">{product.name}</td>
                  <td className="border-b border-line px-5 py-3.5 text-ink">{product.price}</td>
                  <td className="border-b border-line px-5 py-3.5 text-ink">{product.stock}</td>
                  <td className="border-b border-line px-5 py-3.5">
                    <span
                      className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold ${
                        product.stock > 0 ? 'bg-green-50 text-green-800' : 'bg-gray-100 text-gray-600'
                      }`}
                    >
                      {product.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="m-5 rounded-lg bg-surface-alt px-3.5 py-3 text-[0.82rem] text-muted">
          Vista de ejemplo. El CRUD se conectará a <code>/api/v1/productos/</code>.
        </p>
      </section>
    </div>
  )
}
