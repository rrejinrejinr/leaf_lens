import { Navigate, Route, Routes } from 'react-router-dom'
import AppLayout from './components/layout/AppLayout'
import Diagnose from './pages/Diagnose'
import NotBuilt from './pages/NotBuilt'

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Diagnose />} />
        <Route
          path="assistant"
          element={
            <NotBuilt
              title="Assistant"
              description="The chatbot is built after the backend retrieval pipeline (PDF extraction, embeddings, FAISS) exists."
            />
          }
        />
        <Route
          path="knowledge"
          element={
            <NotBuilt
              title="Knowledge base"
              description="Document management is built after the knowledge-base endpoints exist."
            />
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}