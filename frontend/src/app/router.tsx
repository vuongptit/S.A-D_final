import { createBrowserRouter, Navigate } from "react-router-dom";
import { AppLayout } from "../components/layout/AppLayout";
import { AdminRoute } from "../components/layout/AdminRoute";
import { ProtectedRoute } from "../components/layout/ProtectedRoute";
import { AdminDashboardPage } from "../features/admin/AdminDashboardPage";
import { AdminLayout } from "../features/admin/AdminLayout";
import { AdminOrdersPage } from "../features/admin/AdminOrdersPage";
import { AdminProductsPage } from "../features/admin/AdminProductsPage";
import { LoginPage } from "../features/auth/LoginPage";
import { RegisterPage } from "../features/auth/RegisterPage";
import { ProductListPage } from "../features/products/ProductListPage";
import { ProductDetailPage } from "../features/products/ProductDetailPage";
import { CartPage } from "../features/cart/CartPage";
import { ProfilePage } from "../features/profile/ProfilePage";
import { OrdersListPage } from "../features/orders/OrdersListPage";
import { OrderDetailPage } from "../features/orders/OrderDetailPage";
import { VNPayReturnPage } from "../features/payments/VNPayReturnPage";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppLayout />,
    children: [
      { index: true, element: <Navigate to="/products" replace /> },
      { path: "products", element: <ProductListPage /> },
      { path: "products/:id", element: <ProductDetailPage /> },
      { path: "login", element: <LoginPage /> },
      { path: "register", element: <RegisterPage /> },
      { path: "payment/vnpay/return", element: <VNPayReturnPage /> },
      {
        path: "admin",
        element: (
          <AdminRoute>
            <AdminLayout />
          </AdminRoute>
        ),
        children: [
          { index: true, element: <AdminDashboardPage /> },
          { path: "products", element: <AdminProductsPage /> },
          { path: "orders", element: <AdminOrdersPage /> },
        ],
      },
      {
        path: "cart",
        element: (
          <ProtectedRoute>
            <CartPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "orders",
        element: (
          <ProtectedRoute>
            <OrdersListPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "orders/:id",
        element: (
          <ProtectedRoute>
            <OrderDetailPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "profile",
        element: (
          <ProtectedRoute>
            <ProfilePage />
          </ProtectedRoute>
        ),
      },
    ],
  },
  { path: "*", element: <Navigate to="/products" replace /> },
]);
