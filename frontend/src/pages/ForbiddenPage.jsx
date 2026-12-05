import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function ForbiddenPage() {
  const { user } = useAuth();
  const home = user?.role === 'ADMIN' ? '/admin/rooms' : user ? '/student' : '/login';
  return (
    <div className="message-page">
      <h1>403</h1>
      <p>You do not have permission to view this page.</p>
      <Link className="btn btn-primary" to={home}>Go to my home page</Link>
    </div>
  );
}
