import { Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from './components/layout/AppLayout'
import Diagnose from './pages/Diagnose'
import Assistant from './pages/Assistant'
import KnowledgeBase from './pages/KnowledgeBase'

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Diagnose />} />
        <Route path="assistant" element={<Assistant />} />
        <Route path="knowledge" element={<KnowledgeBase />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}