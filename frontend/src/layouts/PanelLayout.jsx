import { NavLink, Outlet } from 'react-router-dom'

const navItems = [
  { to: '/panel', label: 'Inicio', end: true },
  { to: '/panel/productos', label: 'Productos' },
  { to: '/panel/pedidos', label: 'Pedidos' },
  { to: '/panel/clientes', label: 'Clientes' },
  { to: '/panel/diseno', label: 'Diseño' },
  { to: '/panel/plan', label: 'Mi plan' },
]

const navLinkClass = ({ isActive }) =>
  `block rounded-lg px-3 py-2.5 text-sm no-underline transition-colors ${
    isActive
      ? 'bg-brand text-white hover:no-underline'
      : 'text-gray-300 hover:bg-sidebar-hover hover:text-white hover:no-underline'
  }`

export default function PanelLayout() {
  return (
    <div className="flex min-h-screen flex-col lg:flex-row">
      <aside className="flex w-full shrink-0 flex-col bg-sidebar p-4 text-gray-200 lg:w-[250px] lg:p-5">
        <div className="mb-4 flex items-center gap-3 border-b border-gray-700 pb-5">
          <span className="inline-flex h-[38px] w-[38px] shrink-0 items-center justify-center rounded-xl bg-brand text-sm font-bold text-white">
            TD
          </span>
          <span className="text-[1.05rem] font-bold text-white">Tienda Digital</span>
        </div>

        <p className="mb-3 px-3 text-[0.8rem] font-medium uppercase tracking-[0.06em] text-gray-400">
          Mi tienda
        </p>

        <nav className="flex flex-row flex-wrap gap-1 lg:flex-col">
          {navItems.map((item) => (
            <NavLink key={item.to} to={item.to} end={item.end} className={navLinkClass}>
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="mt-auto hidden border-t border-gray-700 pt-4 text-xs text-gray-400 lg:block">
          Sesión no conectada (API pendiente)
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex flex-col items-start justify-between gap-3 border-b border-line bg-white px-5 py-4 sm:flex-row sm:items-center lg:px-7">
          <div>
            <p className="text-[1.05rem] font-bold text-ink">Panel del dueño</p>
            <p className="text-sm text-muted">Gestioná tu tienda y tus pedidos.</p>
          </div>
          <div className="flex items-center gap-2.5">
            <span className="inline-flex h-[34px] w-[34px] items-center justify-center rounded-full bg-blue-100 text-sm font-bold text-brand">
              D
            </span>
            <span className="text-sm text-muted">dueño@ejemplo.com</span>
          </div>
        </header>

        <div className="w-full max-w-[1200px] p-5 lg:p-7">
          <Outlet />
        </div>
      </div>
    </div>
  )
}
