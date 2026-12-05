import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

/** Renders children only for a logged-in user with the given role (client-side RBAC). */
export default function ProtectedRoute({ role, children }) {
  const { user, loading } = useAuth();

  if (loading) return <div className="page-loading">Loading…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (role && user.role !== role) return <Navigate to="/forbidden" replace />;
  return children;
}
