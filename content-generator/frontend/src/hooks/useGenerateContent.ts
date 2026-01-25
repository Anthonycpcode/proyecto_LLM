import { useMutation } from '@tanstack/react-query'
import { generateContent } from '@/api/content'
import type { ContentGenerateRequest, ContentGenerateResponse } from '@/api/types'

interface UseGenerateContentOptions {
    onSuccess?: (data: ContentGenerateResponse) => void
    onError?: (error: Error) => void
}

export function useGenerateContent(options?: UseGenerateContentOptions) {
    return useMutation({
        mutationFn: (request: Partial<ContentGenerateRequest> & { topic: string }) =>
            generateContent(request),
        onSuccess: options?.onSuccess,
        onError: options?.onError,
    })
}
