import { Hammer } from 'lucide-react'
import EmptyState from '../components/ui/EmptyState'
import PageHeader from '../components/ui/PageHeader'

export default function NotBuilt({ title, description }) {
  return (
    <>
      <PageHeader title={title} />
      <EmptyState icon={Hammer} title="This page is not built yet" description={description} />
    </>
  )
}