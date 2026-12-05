import { useState } from 'react';
import Modal from './Modal';
import ErrorAlert from './ErrorAlert';
import { vacateRoom } from '../api/roomApi';

/** Confirm removing the present allocation of a room. */
export default function VacateDialog({ room, onClose, onDone }) {
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  const confirm = async () => {
    setSaving(true);
    setError(null);
    try {
      const updated = await vacateRoom(room.id);
      onDone(updated, `Room ${updated.roomNumber} is now available`);
    } catch (err) {
      setError(err);
      setSaving(false);
    }
  };

  return (
    <Modal
      title={`Vacate ${room.roomNumber}?`}
      subtitle={`${room.student.fullName} (${room.student.rollNumber}) will no longer have a room.`}
      onClose={onClose}
      busy={saving}
      footer={
        <>
          <button className="btn btn-ghost" onClick={onClose} disabled={saving}>Cancel</button>
          <button className="btn btn-danger" onClick={confirm} disabled={saving}>
            {saving ? 'Vacating…' : 'Vacate room'}
          </button>
        </>
      }
    >
      <ErrorAlert error={error} />
    </Modal>
  );
}
