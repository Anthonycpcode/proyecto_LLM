/**
 * Tipos TypeScript para la API del Content Generator
 * Sincronizados con los schemas Pydantic del backend
 */

// ============================================================
// CONTENT GENERATION
// ============================================================

export type Platform = "linkedin" | "twitter" | "instagram";

export type Language = "es" | "en" | "it" | "fr" | "pt" | "de";

export interface ContentGenerateRequest {
    topic: string;
    platform: Platform;
    languages: Language[];
    audience: string;
    use_rag: boolean;
    check_quality: boolean;
    auto_improve: boolean;
}

export interface QualityReport {
    score: number;
    passed: boolean;
    issues: string[];
    suggestions: string[];
    conclusions: string[];
}

export interface ContentGenerateResponse {
    posts: Record<string, string>;
    topic: string;
    platform: string;
    base_language: string;
    strategy: Record<string, unknown>;
    quality: QualityReport | null;
    rag_examples_count: number;
    generation_time_ms: number;
    success: boolean;
    warnings: string[];
    created_at: string;
}

export interface ContentGetResponse {
    id: string;
    content: string;
    platform: string;
    base_language: string;
    translations: Record<string, string>;
    strategy: Record<string, unknown>;
    quality_score: number | null;
    status: string;
    created_at: string;
}

// ============================================================
// RAG SYSTEM
// ============================================================

export interface RAGSearchRequest {
    query: string;
    platform?: string;
    limit?: number;
}

export interface RAGSearchResult {
    content: string;
    platform: string;
    similarity_score: number;
    topic_tags: string[];
    hook_type: string | null;
    engagement_rate: number | null;
}

export interface RAGSearchResponse {
    query: string;
    results: RAGSearchResult[];
    total_found: number;
}

export interface RAGAddExampleRequest {
    content: string;
    platform: string;
    topic_tags: string[];
    hook_type?: string;
    metrics?: {
        likes?: number;
        comments?: number;
        shares?: number;
        impressions?: number;
    };
}

export interface RAGAddExampleResponse {
    id: string;
    message: string;
    synced_to_chromadb: boolean;
}

export interface RAGStatsResponse {
    chromadb: {
        total_examples: number;
        collection_name: string;
    };
    mongodb: {
        total_examples: number;
    };
    sync_status: string;
}

// ============================================================
// HEALTH CHECK
// ============================================================

export type ServiceStatusType = "healthy" | "degraded" | "unhealthy";

export interface ServiceStatus {
    name: string;
    status: ServiceStatusType;
    latency_ms: number | null;
    message: string | null;
}

export interface HealthResponse {
    status: ServiceStatusType;
    version: string;
    services: ServiceStatus[];
    timestamp: string;
}

// ============================================================
// ERROR
// ============================================================

export interface ErrorDetail {
    field: string | null;
    message: string;
}

export interface ErrorResponse {
    error: string;
    message: string;
    details: ErrorDetail[];
    request_id?: string;
}

// ============================================================
// CONSTANTS
// ============================================================

export const PLATFORMS: { value: Platform; label: string; icon: string; maxChars: number }[] = [
    { value: "linkedin", label: "LinkedIn", icon: "💼", maxChars: 3000 },
    { value: "twitter", label: "Twitter/X", icon: "𝕏", maxChars: 280 },
    { value: "instagram", label: "Instagram", icon: "📸", maxChars: 2200 },
];

export const LANGUAGES: { value: Language; label: string; flag: string }[] = [
    { value: "es", label: "Español", flag: "🇪🇸" },
    { value: "en", label: "English", flag: "🇺🇸" },
    { value: "it", label: "Italiano", flag: "🇮🇹" },
    { value: "fr", label: "Français", flag: "🇫🇷" },
    { value: "pt", label: "Português", flag: "🇵🇹" },
    { value: "de", label: "Deutsch", flag: "🇩🇪" },
];

export const HOOK_TYPES = [
    "question",
    "statistic",
    "story",
    "controversial",
    "list",
    "quote",
    "challenge",
    "news",
    "curiosity",
    "howto",
] as const;

export type HookType = typeof HOOK_TYPES[number];
