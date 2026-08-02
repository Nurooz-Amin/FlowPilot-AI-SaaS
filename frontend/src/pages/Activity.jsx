import ResourcePage from '../components/ResourcePage'

export default function Activity() {
  return <ResourcePage
    title="Activity"
    subtitle="An immutable company-scoped trail of important user actions."
    endpoint="activity"
    canCreate={false}
    canEdit={false}
    canDelete={false}
    canExport={false}
    columns={[
      { key: 'created_at', label: 'Time', render: (item) => new Date(item.created_at).toLocaleString() },
      { key: 'actor_name', label: 'Actor' },
      { key: 'action', label: 'Action', badge: true },
      { key: 'entity_type', label: 'Entity' },
      { key: 'description', label: 'Description' },
    ]}
    fields={[]}
  />
}
