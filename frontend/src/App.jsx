import { Navigate, Route, Routes } from 'react-router-dom'
import AuthLayout from './layouts/AuthLayout.jsx'
import PanelLayout from './layouts/PanelLayout.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import CustomersPage from './pages/panel/CustomersPage.jsx'
import DashboardPage from './pages/panel/DashboardPage.jsx'
import DesignPage from './pages/panel/DesignPage.jsx'
import OrdersPage from './pages/panel/OrdersPage.jsx'
import PlanPage from './pages/panel/PlanPage.jsx'
import ProductsPage from './pages/panel/ProductsPage.jsx'

export default function App() {
  return (
    <Routes>
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/registro" element={<RegisterPage />} />
      </Route>

      <Route path="/panel" element={<PanelLayout />}>
        <Route index element={<DashboardPage />} />
        <Route path="productos" element={<ProductsPage />} />
        <Route path="pedidos" element={<OrdersPage />} />
        <Route path="clientes" element={<CustomersPage />} />
        <Route path="diseno" element={<DesignPage />} />
        <Route path="plan" element={<PlanPage />} />
      </Route>

      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="*" element={<Navigate to="/login" replace />} />
    </Routes>
  )
}
