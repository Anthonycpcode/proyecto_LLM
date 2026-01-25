import apiClient from './client'
import type { HealthResponse } from './types'

/**
 * Verifica el estado del sistema
 */
export async function checkHealth(): Promise<HealthResponse> {
    const response = await apiClient.get<HealthResponse>('/health')
    return response.data
}

/**
 * Readiness check
 */
export async function checkReady(): Promise<{ ready: boolean }> {
    const response = await apiClient.get('/health/ready')
    return response.data
}

/**
 * Liveness check
 */
export async function checkLive(): Promise<{ alive: boolean }> {
    const response = await apiClient.get('/health/live')
    return response.data
}
