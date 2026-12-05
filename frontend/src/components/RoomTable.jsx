import StatusBadge, { floorLabel } from './StatusBadge';

/** Room list: who the room is allocated to, or that it is available, plus the actions. */
export default function RoomTable({ rooms, onAllocate, onChangeStudent, onTransfer, onVacate }) {
  if (rooms.length === 0) {
    return <div className="empty">No rooms match the selected filters.</div>;
  }
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Hostel</th>
            <th>Floor</th>
            <th>Room</th>
            <th>Status</th>
            <th>Allocated to</th>
            <th style={{ textAlign: 'right' }}>Actions</th>
          </tr>
        </thead>
        <tbody>
          {rooms.map((room) => (
            <tr key={room.id}>
              <td>{room.hostelName}</td>
              <td>{floorLabel(room.floor)}</td>
              <td><strong>{room.roomNumber}</strong></td>
              <td><StatusBadge status={room.status} /></td>
              <td>
                {room.student ? (
                  <div className="occupant">
                    <span>{room.student.fullName} · {room.student.rollNumber}</span>
                    <small>{room.student.domain}</small>
                  </div>
                ) : (
                  <span className="muted">—</span>
                )}
              </td>
              <td>
                <div className="actions">
                  {room.status === 'AVAILABLE' ? (
                    <button className="btn btn-primary btn-sm" onClick={() => onAllocate(room)}>
                      Allocate
                    </button>
                  ) : (
                    <>
                      <button className="btn btn-ghost btn-sm" onClick={() => onChangeStudent(room)}>
                        Change student
                      </button>
                      <button className="btn btn-ghost btn-sm" onClick={() => onTransfer(room)}>
                        Move
                      </button>
                      <button className="btn btn-ghost btn-sm" onClick={() => onVacate(room)}>
                        Vacate
                      </button>
                    </>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
