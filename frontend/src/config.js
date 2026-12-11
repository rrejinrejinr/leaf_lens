export const APP_NAME = 'LeafLens'

// Backend address. Set VITE_API_URL in frontend/.env (see .env.example).
export const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

// Must match API_V1_PREFIX in backend/.env
export const API_PREFIX = '/api/v1'

// These mirror the backend limits (backend/app/config.py).
// They only give instant feedback; the server is the real authority.
export const MAX_UPLOAD_MB = 5
export const ACCEPTED_TYPES = ['image/jpeg', 'image/png', 'image/webp']