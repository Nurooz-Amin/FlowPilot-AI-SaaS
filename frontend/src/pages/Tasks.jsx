import ResourcePage from '../components/ResourcePage'
import { useAuth } from '../context/AuthContext'

export default function Tasks() {
  const { user } = useAuth()
  const managerOrAbove = ['OWNER', 'ADMIN', 'MANAGER'].includes(user?.role)
  return <ResourcePage
    title="Tasks"
    subtitle="Assign ownership, expose blockers and make progress visible across the team."
    endpoint="tasks"
    canCreate={managerOrAbove}
    canEdit
    canDelete={managerOrAbove}
    columns={[
      { key: 'title', label: 'Task' },
      { key: 'status', label: 'Status', badge: true },
      { key: 'priority', label: 'Priority', badge: true },
      { key: 'assigned_to_name', label: 'Assignee' },
      { key: 'progress', label: 'Progress', render: (item) => `${item.progress}%` },
      { key: 'due_date', label: 'Due', render: (item) => item.due_date ? new Date(item.due_date).toLocaleDateString() : '—' },
    ]}
    fields={[
      { name: 'title', label: 'Title', required: true },
      { name: 'description', label: 'Description', type: 'textarea' },
      { name: 'status', label: 'Status', type: 'select', options: ['TODO', 'IN_PROGRESS', 'REVIEW', 'DONE', 'BLOCKED'], required: true },
      { name: 'priority', label: 'Priority', type: 'select', options: ['LOW', 'MEDIUM', 'HIGH', 'URGENT'], required: true },
      { name: 'progress', label: 'Progress', type: 'number' },
      { name: 'due_date', label: 'Due date', type: 'datetime-local' },
    ]}
  />
}
