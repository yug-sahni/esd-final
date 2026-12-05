import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  return (
    <header className="navbar">
      <div className="brand">
        <span className="brand-mark">ERP</span>
        <div>
          <div className="brand-title">Academic ERP</div>
          <div className="brand-sub">Hostel Room Allocation</div>
        </div>
      </div>
      {user && (
        <div className="nav-user">
          {user.pictureUrl && <img src={user.pictureUrl} alt="" referrerPolicy="no-referrer" />}
          <div className="nav-user-text">
            <span>{user.name || user.email}</span>
            <span className={`role-tag role-${user.role.toLowerCase()}`}>
              {user.role === 'ADMIN' ? 'Estate Admin' : 'Student'}
            </span>
          </div>
          <button className="btn btn-ghost" onClick={handleLogout}>
            Log out
          </button>
        </div>
      )}
    </header>
  );
}
