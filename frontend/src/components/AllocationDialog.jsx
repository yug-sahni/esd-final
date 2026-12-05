import { useEffect, useMemo, useState } from 'react';
import Modal from './Modal';
import ErrorAlert from './ErrorAlert';
import { allocateRoom, getStudentsWithoutRoom, reallocateRoom } from '../api/roomApi';

/**
 * Allocate an available room (mode "allocate") or give an allocated room to another
 * student (mode "change"). Only students without a room can be picked.
 */
export default function AllocationDialog({ room, mode, onClose, onDone }) {
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState('');
  const [studentId, setStudentId] = useState('');
  const [touched, setTouched] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    getStudentsWithoutRoom()
      .then(setStudents)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return students;
    return students.filter((s) =>
      `${s.rollNumber} ${s.fullName} ${s.domain}`.toLowerCase().includes(q));
  }, [students, query]);

  // Do not keep a selection that the search box has hidden.
  useEffect(() => {
    if (studentId && !visible.some((s) => String(s.id) === studentId)) setStudentId('');
  }, [visible, studentId]);

  const isChange = mode === 'change';
  const validationError = touched && !studentId ? 'Please select a student' : null;

  const submit = async (e) => {
    e.preventDefault();
    setTouched(true);
    if (!studentId) return;
    setSaving(true);
    setError(null);
    try {
      const id = Number(studentId);
      const updated = isChange ? await reallocateRoom(room.id, id) : await allocateRoom(room.id, id);
      onDone(updated, isChange
        ? `Room ${updated.roomNumber} is now allocated to ${updated.student.rollNumber}`
        : `Room ${updated.roomNumber} allocated to ${updated.student.rollNumber}`);
    } catch (err) {
      setError(err);
      setSaving(false);
    }
  };

  return (
    <Modal
      title={isChange ? `Change student in ${room.roomNumber}` : `Allocate ${room.roomNumber}`}
      subtitle={isChange
        ? `Currently allocated to ${room.student.fullName} (${room.student.rollNumber}). They will no longer have a room.`
        : `${room.hostelName} hostel, ${room.floor === 0 ? 'ground floor' : `floor ${room.floor}`}`}
      onClose={onClose}
      busy={saving}
      footer={
        <>
          <button className="btn btn-ghost" onClick={onClose} disabled={saving}>Cancel</button>
          <button className="btn btn-primary" form="allocation-form" type="submit" disabled={saving || loading}>
            {saving ? 'Saving…' : isChange ? 'Change student' : 'Allocate'}
          </button>
        </>
      }
    >
      <ErrorAlert error={error} />
      <form id="allocation-form" onSubmit={submit} noValidate>
        {loading ? (
          <p className="muted">Loading students…</p>
        ) : students.length === 0 ? (
          <div className="alert alert-info">Every student already has a room. Vacate a room first.</div>
        ) : (
          <>
            <div className="field" style={{ marginBottom: 12 }}>
              <label htmlFor="student-search">Find student</label>
              <input
                id="student-search"
                type="search"
                placeholder="Roll number, name or domain"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
            </div>
            <div className={`field ${validationError ? 'field-error' : ''}`}>
              <label htmlFor="student-select">Student without a room ({visible.length})</label>
              <select
                id="student-select"
                value={studentId}
                onChange={(e) => setStudentId(e.target.value)}
                onBlur={() => setTouched(true)}
                size={Math.min(8, Math.max(visible.length, 2))}
              >
                {/* Matches the empty value. Without it React marks the first student as selected,
                    and clicking that student would not fire onChange. */}
                <option value="" hidden disabled />
                {visible.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.rollNumber} · {s.fullName} · {s.domain}
                  </option>
                ))}
              </select>
              {validationError && <span className="field-error-text">{validationError}</span>}
            </div>
          </>
        )}
      </form>
    </Modal>
  );
}
