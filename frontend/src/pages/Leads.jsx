import ResourcePage from '../components/ResourcePage'
import { useAuth } from '../context/AuthContext'

export default function Leads() {
  const { user } = useAuth()
  const canWrite = user?.role !== 'EMPLOYEE'
  return <ResourcePage
    title="Leads"
    subtitle="Track opportunities from first contact to won revenue with clear pipeline stages."
    endpoint="leads"
    canCreate={canWrite}
    canEdit={canWrite}
    canDelete={canWrite}
    columns={[
      { key: 'name', label: 'Lead' },
      { key: 'organization', label: 'Organization' },
      { key: 'status', label: 'Stage', badge: true },
      { key: 'source', label: 'Source' },
      { key: 'estimated_value', label: 'Value', render: (item) => `$${Number(item.estimated_value).toLocaleString()}` },
      { key: 'probability', label: 'Probability', render: (item) => `${item.probability}%` },
    ]}
    fields={[
      { name: 'name', label: 'Name', required: true },
      { name: 'organization', label: 'Organization' },
      { name: 'email', label: 'Email', type: 'email' },
      { name: 'phone', label: 'Phone' },
      { name: 'source', label: 'Source' },
      { name: 'status', label: 'Stage', type: 'select', options: ['NEW', 'CONTACTED', 'QUALIFIED', 'WON', 'LOST'], required: true },
      { name: 'estimated_value', label: 'Estimated value', type: 'number' },
      { name: 'probability', label: 'Probability', type: 'number' },
      { name: 'notes', label: 'Notes', type: 'textarea' },
    ]}
  />
}
