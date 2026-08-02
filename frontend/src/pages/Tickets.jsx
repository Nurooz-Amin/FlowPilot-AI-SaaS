import ResourcePage from '../components/ResourcePage'
import { useAuth } from '../context/AuthContext'

export default function Tickets() {
  const { user } = useAuth()
  const managerOrAbove = ['OWNER', 'ADMIN', 'MANAGER'].includes(user?.role)
  return <ResourcePage
    title="Tickets"
    subtitle="Resolve customer requests with clear ownership, priority and lifecycle tracking."
    endpoint="tickets"
    exportName="tickets"
    canDelete={managerOrAbove}
    columns={[
      { key: 'subject', label: 'Subject' },
      { key: 'status', label: 'Status', badge: true },
      { key: 'priority', label: 'Priority', badge: true },
      { key: 'customer_name', label: 'Customer' },
      { key: 'assigned_to_name', label: 'Assignee' },
      { key: 'created_at', label: 'Created', render: (item) => new Date(item.created_at).toLocaleDateString() },
    ]}
    fields={[
      { name: 'subject', label: 'Subject', required: true },
      { name: 'description', label: 'Description', type: 'textarea', required: true },
      { name: 'status', label: 'Status', type: 'select', options: ['OPEN', 'IN_PROGRESS', 'WAITING', 'RESOLVED', 'CLOSED'], required: true },
      { name: 'priority', label: 'Priority', type: 'select', options: ['LOW', 'MEDIUM', 'HIGH', 'URGENT'], required: true },
    ]}
  />
}
