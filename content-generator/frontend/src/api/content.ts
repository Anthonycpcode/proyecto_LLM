import apiClient from './client'
import type {
    ContentGenerateRequest,
    ContentGenerateResponse,
    ContentGetResponse,
} from './types'

/**
 * Genera contenido multi-idioma
 */
export async function generateContent(
    request: Partial<ContentGenerateRequest> & { topic: string }
): Promise<ContentGenerateResponse> {
    const payload: ContentGenerateRequest = {
        topic: request.topic,
        platform: request.platform ?? 'linkedin',
        languages: request.languages ?? ['es', 'en'],
        audience: request.audience ?? 'profesionales tech',
        use_rag: request.use_rag ?? true,
        check_quality: request.check_quality ?? true,
        auto_improve: request.auto_improve ?? true,
    }

    const response = await apiClient.post<ContentGenerateResponse>(
        '/content/generate',
        payload
    )
    return response.data
}

/**
 * Obtiene un post generado por ID
 */
export async function getContent(postId: string): Promise<ContentGetResponse> {
    const response = await apiClient.get<ContentGetResponse>(`/content/${postId}`)
    return response.data
}

/**
 * Lista posts recientes
 */
export async function listContent(params?: {
    status?: string
    platform?: string
    limit?: number
}): Promise<ContentGetResponse[]> {
    const response = await apiClient.get<ContentGetResponse[]>('/content/', {
        params,
    })
    return response.data
}
