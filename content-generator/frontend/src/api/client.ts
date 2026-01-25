// frontend/src/api/client.ts
/**
 * Cliente HTTP para la API del Content Generator
 * Configurado con Axios y manejo de errores
 */
import axios, { AxiosError, type AxiosInstance } from "axios";
import type {
    ContentGenerateRequest,
    ContentGenerateResponse,
    ContentGetResponse,
    RAGSearchResponse,
    RAGAddExampleRequest,
    RAGAddExampleResponse,
    RAGStatsResponse,
    HealthResponse,
    ErrorResponse,
} from "./types";

// ============================================================
// CONFIGURACIÓN
// ============================================================

const API_BASE_URL = "/api/v1";

const apiClient: AxiosInstance = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        "Content-Type": "application/json",
    },
    timeout: 120000, // 2 minutos para generación con LLM
});

// ============================================================
// INTERCEPTORS
// ============================================================

apiClient.interceptors.response.use(
    (response) => response,
    (error: AxiosError<ErrorResponse>) => {
        const message = error.response?.data?.message || error.message || "Error desconocido";
        console.error("API Error:", message);
        return Promise.reject(error);
    }
);

// ============================================================
// CONTENT API
// ============================================================

export const contentApi = {
    /**
     * Genera contenido multi-idioma
     */
    generate: async (request: Partial<ContentGenerateRequest>): Promise<ContentGenerateResponse> => {
        const payload: ContentGenerateRequest = {
            topic: request.topic || "",
            platform: request.platform || "linkedin",
            languages: request.languages || ["es", "en"],
            audience: request.audience || "profesionales tech",
            use_rag: request.use_rag ?? true,
            check_quality: request.check_quality ?? true,
            auto_improve: request.auto_improve ?? true,
        };
        const { data } = await apiClient.post<ContentGenerateResponse>("/content/generate", payload);
        return data;
    },

    /**
     * Obtiene un post por ID
     */
    getById: async (id: string): Promise<ContentGetResponse> => {
        const { data } = await apiClient.get<ContentGetResponse>(`/content/${id}`);
        return data;
    },

    /**
     * Lista posts recientes
     */
    list: async (params?: {
        status?: string;
        platform?: string;
        limit?: number;
    }): Promise<ContentGetResponse[]> => {
        const { data } = await apiClient.get<ContentGetResponse[]>("/content/", { params });
        return data;
    },
};

// ============================================================
// RAG API
// ============================================================

export const ragApi = {
    /**
     * Busca posts similares
     */
    search: async (query: string, platform?: string, limit = 5): Promise<RAGSearchResponse> => {
        const { data } = await apiClient.get<RAGSearchResponse>("/rag/search", {
            params: { query, platform, limit },
        });
        return data;
    },

    /**
     * Agrega un ejemplo al sistema RAG
     */
    addExample: async (request: RAGAddExampleRequest): Promise<RAGAddExampleResponse> => {
        const { data } = await apiClient.post<RAGAddExampleResponse>("/rag/examples", request);
        return data;
    },

    /**
     * Obtiene estadísticas del sistema RAG
     */
    getStats: async (): Promise<RAGStatsResponse> => {
        const { data } = await apiClient.get<RAGStatsResponse>("/rag/stats");
        return data;
    },
};

// ============================================================
// HEALTH API
// ============================================================

export const healthApi = {
    /**
     * Verifica el estado del sistema
     */
    check: async (): Promise<HealthResponse> => {
        const { data } = await apiClient.get<HealthResponse>("/health");
        return data;
    },

    /**
     * Readiness check
     */
    ready: async (): Promise<{ ready: boolean }> => {
        const { data } = await apiClient.get<{ ready: boolean }>("/health/ready");
        return data;
    },

    /**
     * Liveness check
     */
    live: async (): Promise<{ alive: boolean }> => {
        const { data } = await apiClient.get<{ alive: boolean }>("/health/live");
        return data;
    },
};

// Export default client for custom requests
export default apiClient;
