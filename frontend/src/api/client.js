import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export async function sendChatMessage({ message, formState, interactionId }) {
  const { data } = await apiClient.post('/api/chat', {
    message,
    form_state: formState,
    interaction_id: interactionId,
  })
  return data
}
