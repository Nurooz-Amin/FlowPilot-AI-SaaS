import ResourcePage from '../components/ResourcePage'
import { useAuth } from '../context/AuthContext'

export default function Customers() {
  const { user } = useAuth()
  const canWrite = user?.role !== 'EMPLOYEE'
  return <ResourcePage
    title="Customers"
    subtitle="Keep every customer profile, contact detail and account note in one secure view."
    endpoint="customers"
    canCreate={canWrite}
    canEdit={canWrite}
    canDelete={canWrite}
    columns={[
      { key: 'name', label: 'Customer' },
      { key: 'organization', label: 'Organization' },
      { key: 'email', label: 'Email' },
      { key: 'phone', label: 'Phone' },
      { key: 'is_active', label: 'Status', render: (item) => item.is_active ? 'Active' : 'Inactive' },
    ]}
    fields={[
      { name: 'name', label: 'Name', required: true },
      { name: 'organization', label: 'Organization' },
      { name: 'email', label: 'Email', type: 'email' },
      { name: 'phone', label: 'Phone' },
      { name: 'address', label: 'Address', type: 'textarea' },
      { name: 'notes', label: 'Notes', type: 'textarea' },
    ]}
  />
}
