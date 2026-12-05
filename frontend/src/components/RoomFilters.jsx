import { floorLabel } from './StatusBadge';

/** Filter bar: availability, hostel, floor and free-text search. */
export default function RoomFilters({ filters, options, onChange, onReset }) {
  const set = (key) => (e) => onChange({ ...filters, [key]: e.target.value });
  const isFiltered = Object.values(filters).some((v) => v !== '');

  return (
    <div className="filters">
      <div className="field">
        <label htmlFor="f-status">Availability</label>
        <select id="f-status" value={filters.status} onChange={set('status')}>
          <option value="">All rooms</option>
          <option value="AVAILABLE">Available</option>
          <option value="ALLOCATED">Allocated</option>
        </select>
      </div>
      <div className="field">
        <label htmlFor="f-hostel">Hostel</label>
        <select id="f-hostel" value={filters.hostel} onChange={set('hostel')}>
          <option value="">All hostels</option>
          {options.hostels.map((h) => (
            <option key={h} value={h}>{h}</option>
          ))}
        </select>
      </div>
      <div className="field">
        <label htmlFor="f-floor">Floor</label>
        <select id="f-floor" value={filters.floor} onChange={set('floor')}>
          <option value="">All floors</option>
          {options.floors.map((f) => (
            <option key={f} value={f}>{floorLabel(f)}</option>
          ))}
        </select>
      </div>
      <div className="field field-grow">
        <label htmlFor="f-search">Search</label>
        <input
          id="f-search"
          type="search"
          maxLength={50}
          placeholder="Room number, roll number or student name"
          value={filters.search}
          onChange={set('search')}
        />
      </div>
      <button className="btn btn-ghost" onClick={onReset} disabled={!isFiltered}>
        Reset
      </button>
    </div>
  );
}
