/** Shows an ApiError message plus any field-level validation errors from the backend. */
export default function ErrorAlert({ error }) {
  if (!error) return null;
  const fields = Object.entries(error.fieldErrors || {});
  return (
    <div className="alert alert-error" role="alert">
      {error.message}
      {fields.length > 0 && (
        <ul>
          {fields.map(([field, msg]) => (
            <li key={field}>
              <strong>{field}</strong>: {msg}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
