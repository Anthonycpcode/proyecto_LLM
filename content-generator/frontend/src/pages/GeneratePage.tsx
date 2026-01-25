import { useState } from 'react'
import { ContentForm } from '@/components/ContentForm'
import { PostPreview } from '@/components/PostPreview'
import { PostSkeleton } from '@/components/ui/skeleton'
import { useGenerateContent } from '@/hooks/useGenerateContent'
import type { ContentGenerateResponse, ContentGenerateRequest } from '@/api/types'
import { toast } from 'sonner'
import { Sparkles, Zap, Globe, Shield } from 'lucide-react'

export function GeneratePage() {
    const [result, setResult] = useState<ContentGenerateResponse | null>(null)
    const [lastRequest, setLastRequest] = useState<Partial<ContentGenerateRequest> & { topic: string } | null>(null)

    const { mutate: generate, isPending } = useGenerateContent({
        onSuccess: (data) => {
            setResult(data)
            if (data.success) {
                toast.success('¡Contenido generado exitosamente!')
            } else {
                toast.warning('Contenido generado con advertencias')
            }
        },
        onError: (error) => {
            toast.error(`Error: ${error.message}`)
        },
    })

    const handleSubmit = (data: Partial<ContentGenerateRequest> & { topic: string }) => {
        setLastRequest(data)
        generate(data)
    }

    const handleRegenerate = () => {
        if (lastRequest) {
            generate(lastRequest)
        }
    }

    return (
        <div className="container mx-auto px-4 py-8">
            <div className="max-w-4xl mx-auto space-y-8">
                {/* Form */}
                <ContentForm onSubmit={handleSubmit} isLoading={isPending} />

                {/* Loading State */}
                {isPending && !result && (
                    <div className="space-y-4">
                        <div className="flex items-center justify-center gap-2 text-primary">
                            <Sparkles className="h-5 w-5 animate-pulse" />
                            <span className="text-sm font-medium">Generando contenido con IA...</span>
                        </div>
                        <PostSkeleton />
                    </div>
                )}

                {/* Result */}
                {result && (
                    <PostPreview
                        result={result}
                        onRegenerate={handleRegenerate}
                        isRegenerating={isPending}
                    />
                )}

                {/* Empty State - Enhanced */}
                {!result && !isPending && (
                    <div className="text-center py-16 space-y-8">
                        <div className="space-y-3">
                            <div className="flex justify-center">
                                <div className="h-16 w-16 rounded-2xl bg-gradient-to-br from-primary/20 to-primary/5 border border-primary/20 flex items-center justify-center">
                                    <Sparkles className="h-8 w-8 text-primary" />
                                </div>
                            </div>
                            <h2 className="text-2xl font-semibold">Crea contenido increíble</h2>
                            <p className="text-muted-foreground max-w-md mx-auto">
                                Ingresa un tema y genera posts optimizados para redes sociales en múltiples idiomas
                            </p>
                        </div>

                        {/* Features grid */}
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 max-w-2xl mx-auto pt-4">
                            <div className="flex flex-col items-center gap-2 p-4 rounded-lg border bg-card/50">
                                <Zap className="h-6 w-6 text-yellow-500" />
                                <span className="font-medium text-sm">Rápido</span>
                                <span className="text-xs text-muted-foreground">~20-40 segundos</span>
                            </div>
                            <div className="flex flex-col items-center gap-2 p-4 rounded-lg border bg-card/50">
                                <Globe className="h-6 w-6 text-blue-500" />
                                <span className="font-medium text-sm">Multi-idioma</span>
                                <span className="text-xs text-muted-foreground">6 idiomas</span>
                            </div>
                            <div className="flex flex-col items-center gap-2 p-4 rounded-lg border bg-card/50">
                                <Shield className="h-6 w-6 text-green-500" />
                                <span className="font-medium text-sm">Calidad</span>
                                <span className="text-xs text-muted-foreground">Validación IA</span>
                            </div>
                        </div>
                    </div>
                )}
            </div>
        </div>
    )
}
