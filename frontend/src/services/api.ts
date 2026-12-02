import axios from 'axios'

export interface HealthResponse {
  status: string
  application: string
  version: string
  environment: string
}

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 10000,
})

export async function getSystemHealth(): Promise<HealthResponse> {
  const response = await api.get<HealthResponse>('/health')
  return response.data
}

export default api
