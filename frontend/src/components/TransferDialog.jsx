import { useEffect, useState } from 'react';
import Modal from './Modal';
import ErrorAlert from './ErrorAlert';
import { floorLabel } from './StatusBadge';
import { getRooms, transferRoom } from '../api/roomApi';

/** Move the occupant of a room to another available room. */
export default function TransferDialog({ room, onClose, onDone }) {
  const [targets, setTargets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [targetId, setTargetId] = useState('');
  const [touched, setTouched] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    getRooms({ status: 'AVAILABLE' })
      .then((data) => setTargets(data.rooms))
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  const validationError = touched && !targetId ? 'Please select the new room' : null;

  const submit = async (e) => {
    e.preventDefault();
    setTouched(true);
    if (!targetId) return;
    setSaving(true);
    setError(null);
    try {
      const updated = await transferRoom(room.id, Number(targetId));
      onDone(updated, `${updated.student.rollNumber} moved from ${room.roomNumber} to ${updated.roomNumber}`);
    } catch (err) {
      setError(err);
      setSaving(false);
    }
  };

  return (
    <Modal
      title={`Move ${room.student.fullName}`}
      subtitle={`${room.student.rollNumber} is currently in ${room.roomNumber} (${room.hostelName}). The old room will become available.`}
      onClose={onClose}
      busy={saving}
      footer={
        <>
          <button className="btn btn-ghost" onClick={onClose} disabled={saving}>Cancel</button>
          <button className="btn btn-primary" form="transfer-form" type="submit" disabled={saving || loading}>
            {saving ? 'Moving…' : 'Move student'}
          </button>
        </>
      }
    >
      <ErrorAlert error={error} />
      <form id="transfer-form" onSubmit={submit} noValidate>
        {loading ? (
          <p className="muted">Loading available rooms…</p>
        ) : targets.length === 0 ? (
          <div className="alert alert-info">There are no available rooms to move to.</div>
        ) : (
          <div className={`field ${validationError ? 'field-error' : ''}`}>
            <label htmlFor="target-room">New room</label>
            <select
              id="target-room"
              value={targetId}
              onChange={(e) => setTargetId(e.target.value)}
              onBlur={() => setTouched(true)}
            >
              <option value="">Select an available room</option>
              {targets.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.roomNumber} · {t.hostelName} · {floorLabel(t.floor)}
                </option>
              ))}
            </select>
            {validationError && <span className="field-error-text">{validationError}</span>}
          </div>
        )}
      </form>
    </Modal>
  );
}
