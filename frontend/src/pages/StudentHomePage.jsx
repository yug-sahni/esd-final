import { useEffect, useState } from 'react';
import { getAvailableRooms, getMyRoom } from '../api/studentApi';
import ErrorAlert from '../components/ErrorAlert';
import StatusBadge, { floorLabel } from '../components/StatusBadge';

/** Read-only view for the NORMAL USER (student): own room + rooms still available. */
export default function StudentHomePage() {
  const [mine, setMine] = useState(null);
  const [available, setAvailable] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([getMyRoom(), getAvailableRooms()])
      .then(([myRoom, rooms]) => {
        setMine(myRoom);
        setAvailable(rooms);
      })
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="page-loading">Loading…</div>;
  if (error) return <ErrorAlert error={error} />;

  const { student, room } = mine;
  const initials = student.fullName.split(' ').map((p) => p[0]).join('').slice(0, 2);

  return (
    <>
      <div className="page-header">
        <div>
          <h1>My hostel room</h1>
          <p className="muted">Room allocation is managed by the Estate office.</p>
        </div>
      </div>

      <div className="card">
        <div className="card-body">
          <div className="profile">
            <div className="avatar">{initials}</div>
            <div>
              <h2 style={{ margin: 0 }}>{student.fullName}</h2>
              <div className="muted">{student.rollNumber} · {student.domain}</div>
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="card-body">
          <h2>Allocation</h2>
          {room ? (
            <>
              <div className="room-highlight">{room.roomNumber}</div>
              <div className="details">
                <div><span>Hostel</span><span>{room.hostelName}</span></div>
                <div><span>Floor</span><span>{floorLabel(room.floor)}</span></div>
                <div><span>Status</span><span><StatusBadge status={room.status} /></span></div>
              </div>
            </>
          ) : (
            <div className="alert alert-info">
              You have not been allocated a hostel room yet. Please contact the Estate office.
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <div className="card-body" style={{ paddingBottom: 0 }}>
          <h2>Available rooms ({available.length})</h2>
        </div>
        {available.length === 0 ? (
          <div className="empty">No rooms are available at the moment.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Hostel</th>
                  <th>Floor</th>
                  <th>Room</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {available.map((r) => (
                  <tr key={r.id}>
                    <td>{r.hostelName}</td>
                    <td>{floorLabel(r.floor)}</td>
                    <td><strong>{r.roomNumber}</strong></td>
                    <td><StatusBadge status={r.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}
