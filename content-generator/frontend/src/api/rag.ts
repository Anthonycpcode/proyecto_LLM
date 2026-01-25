import apiClient from './client'
import type {
    RAGSearchRequest,
    RAGSearchResponse,
    RAGAddExampleRequest,
    RAGAddExampleResponse,
} from './types'

/**
 * Busca posts similares en el sistema RAG
 */
export async function searchSimilar(
    query: string,
    options?: { platform?: string; limit?: number }
): Promise<RAGSearchResponse> {
    const response = await apiClient.get<RAGSearchResponse>('/rag/search', {
        params: {
            query,
            platform: options?.platform,
            limit: options?.limit ?? 5,
        },
    })
    return response.data
}

/**
 * Búsqueda RAG usando POST (para queries largas)
 */
export async function searchSimilarPost(
    request: RAGSearchRequest
): Promise<RAGSearchResponse> {
    const response = await apiClient.post<RAGSearchResponse>('/rag/search', request)
    return response.data
}

/**
 * Agrega un ejemplo al sistema RAG
 */
export async function addExample(
    request: RAGAddExampleRequest
): Promise<RAGAddExampleResponse> {
    const response = await apiClient.post<RAGAddExampleResponse>(
        '/rag/examples',
        request
    )
    return response.data
}

/**
 * Obtiene estadísticas del sistema RAG
 */
export async function getRAGStats(): Promise<{
    chromadb: { total_examples: number; collection_name: string }
    mongodb: { total_examples: number }
    sync_status: string
}> {
    const response = await apiClient.get('/rag/stats')
    return response.data
}
