const inputClass =
  'w-full rounded-lg border border-gray-300 bg-white px-3.5 py-2.5 text-[0.95rem] text-ink outline-none transition focus:border-brand focus:ring-2 focus:ring-brand/20'

export default function DesignPage() {
  return (
    <div>
      <div className="mb-6">
        <h1 className="mb-1.5 text-[1.6rem] font-bold leading-tight text-ink">Diseño de la tienda</h1>
        <p className="text-muted">Personalizá cómo se ve tu tienda pública.</p>
      </div>

      <section className="rounded-[10px] border border-line bg-white shadow-sm">
        <form className="flex max-w-[520px] flex-col gap-4 p-5" onSubmit={(event) => event.preventDefault()}>
          <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
            <span>Nombre de la tienda</span>
            <input type="text" placeholder="Mi tienda" className={inputClass} />
          </label>
          <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
            <span>Color principal</span>
            <div className="flex items-center gap-3">
              <input
                type="color"
                defaultValue="#2563eb"
                className="h-[42px] w-[52px] shrink-0 rounded-lg border border-gray-300 bg-white p-1"
              />
              <input type="text" defaultValue="#2563eb" className={inputClass} />
            </div>
          </label>
          <label className="flex flex-col gap-1.5 text-sm font-medium text-ink">
            <span>Logo</span>
            <input type="file" accept="image/*" disabled className={inputClass} />
            <span className="text-[0.82rem] font-normal text-muted">La subida de imágenes usará Cloudinary (etapa 6).</span>
          </label>
          <button
            type="submit"
            className="mt-1 inline-flex w-fit items-center justify-center rounded-lg bg-brand px-5 py-3 text-[0.95rem] font-semibold text-white transition hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-65"
            disabled
          >
            Guardar cambios
          </button>
        </form>
      </section>
    </div>
  )
}
