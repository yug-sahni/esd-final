export default function StatusBadge({ status }) {
  const available = status === 'AVAILABLE';
  return (
    <span className={`badge ${available ? 'badge-available' : 'badge-allocated'}`}>
      {available ? 'Available' : 'Allocated'}
    </span>
  );
}

export const floorLabel = (floor) => (floor === 0 ? 'Ground' : `Floor ${floor}`);
