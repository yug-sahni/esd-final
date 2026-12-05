import { useCallback, useEffect, useRef, useState } from 'react';
import { getRoomFilterOptions, getRooms } from '../api/roomApi';
import AllocationDialog from '../components/AllocationDialog';
import ErrorAlert from '../components/ErrorAlert';
import RoomFilters from '../components/RoomFilters';
import RoomTable from '../components/RoomTable';
import { Toast, useToast } from '../components/Toast';
import TransferDialog from '../components/TransferDialog';
import VacateDialog from '../components/VacateDialog';

const EMPTY_FILTERS = { status: '', hostel: '', floor: '', search: '' };

/** Use case 7.1 main screen for the estate employee (ADMIN). */
export default function AdminRoomsPage() {
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [options, setOptions] = useState({ hostels: [], floors: [] });
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [dialog, setDialog] = useState(null); // { type, room }
  const { toast, show, hide } = useToast();
  const requestId = useRef(0);

  // Wait until the user stops typing before searching.
  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(filters.search), 300);
    return () => clearTimeout(t);
  }, [filters.search]);

  const loadRooms = useCallback(async () => {
    const id = ++requestId.current;
    setLoading(true);
    try {
      const result = await getRooms({
        status: filters.status,
        hostel: filters.hostel,
        floor: filters.floor,
        search: debouncedSearch.trim(),
      });
      if (id === requestId.current) {
        setData(result);
        setError(null);
      }
    } catch (err) {
      if (id === requestId.current) setError(err);
    } finally {
      if (id === requestId.current) setLoading(false);
    }
  }, [filters.status, filters.hostel, filters.floor, debouncedSearch]);

  useEffect(() => {
    loadRooms();
  }, [loadRooms]);

  useEffect(() => {
    getRoomFilterOptions().then(setOptions).catch(setError);
  }, []);

  const closeDialog = useCallback(() => setDialog(null), []);
  const onDone = (_updated, message) => {
    setDialog(null);
    show(message, 'success');
    loadRooms();
  };

  return (
    <>
      <div className="page-header">
        <div>
          <h1>Hostel rooms</h1>
          <p className="muted">View all rooms, see who they are allocated to, and allocate or modify allocations.</p>
        </div>
        <button className="btn btn-ghost" onClick={loadRooms} disabled={loading}>
          {loading ? 'Refreshing…' : 'Refresh'}
        </button>
      </div>

      <div className="stats">
        <div className="stat">
          <div className="stat-label">Rooms shown</div>
          <div className="stat-value">{data?.total ?? '–'}</div>
        </div>
        <div className="stat stat-available">
          <div className="stat-label">Available</div>
          <div className="stat-value">{data?.available ?? '–'}</div>
        </div>
        <div className="stat stat-allocated">
          <div className="stat-label">Allocated</div>
          <div className="stat-value">{data?.allocated ?? '–'}</div>
        </div>
      </div>

      <div className="card">
        <RoomFilters
          filters={filters}
          options={options}
          onChange={setFilters}
          onReset={() => setFilters(EMPTY_FILTERS)}
        />
        {error && (
          <div style={{ padding: '0 16px' }}>
            <ErrorAlert error={error} />
          </div>
        )}
        {data ? (
          <RoomTable
            rooms={data.rooms}
            onAllocate={(room) => setDialog({ type: 'allocate', room })}
            onChangeStudent={(room) => setDialog({ type: 'change', room })}
            onTransfer={(room) => setDialog({ type: 'transfer', room })}
            onVacate={(room) => setDialog({ type: 'vacate', room })}
          />
        ) : (
          !error && <div className="empty">Loading rooms…</div>
        )}
      </div>

      {(dialog?.type === 'allocate' || dialog?.type === 'change') && (
        <AllocationDialog room={dialog.room} mode={dialog.type} onClose={closeDialog} onDone={onDone} />
      )}
      {dialog?.type === 'transfer' && <TransferDialog room={dialog.room} onClose={closeDialog} onDone={onDone} />}
      {dialog?.type === 'vacate' && <VacateDialog room={dialog.room} onClose={closeDialog} onDone={onDone} />}

      <Toast toast={toast} onClose={hide} />
    </>
  );
}
