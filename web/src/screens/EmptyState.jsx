export default function EmptyState({ copy }) {
  return (
    <p className="empty-state" role="status">
      {copy.preparing}
    </p>
  );
}
