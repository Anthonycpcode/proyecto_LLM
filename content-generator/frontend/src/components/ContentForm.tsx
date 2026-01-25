import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { Input } from '@/components/ui/input'
import { PlatformSelector } from './PlatformSelector'
import { LanguageSelector } from './LanguageSelector'
import { Sparkles, Settings2 } from 'lucide-react'
import type { Platform, Language, ContentGenerateRequest } from '@/api/types'
import { PLATFORMS, LANGUAGES } from '@/api/types'

interface ContentFormProps {
    onSubmit: (data: Partial<ContentGenerateRequest> & { topic: string }) => void
    isLoading?: boolean
}

export function ContentForm({ onSubmit, isLoading }: ContentFormProps) {
    const [topic, setTopic] = useState('')
    const [platform, setPlatform] = useState<Platform>('linkedin')
    const [languages, setLanguages] = useState<Language[]>(['es', 'en'])
    const [audience, setAudience] = useState('profesionales tech')
    const [showAdvanced, setShowAdvanced] = useState(false)
    const [useRag, setUseRag] = useState(true)
    const [checkQuality, setCheckQuality] = useState(true)
    const [autoImprove, setAutoImprove] = useState(true)

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault()
        if (!topic.trim()) return

        onSubmit({
            topic: topic.trim(),
            platform,
            languages,
            audience,
            use_rag: useRag,
            check_quality: checkQuality,
            auto_improve: autoImprove,
        })
    }

    return (
        <Card>
            <CardHeader>
                <CardTitle className="flex items-center gap-2">
                    <Sparkles className="h-5 w-5 text-primary" />
                    Generador de Contenido
                </CardTitle>
                <CardDescription>
                    Crea posts optimizados para redes sociales con IA
                </CardDescription>
            </CardHeader>

            <CardContent>
                <form onSubmit={handleSubmit} className="space-y-6">
                    {/* Topic */}
                    <div className="space-y-2">
                        <label className="text-sm font-medium">📝 Tema del Post</label>
                        <Textarea
                            value={topic}
                            onChange={(e) => setTopic(e.target.value)}
                            placeholder="Ej: 5 lecciones de liderazgo que aprendí en startups..."
                            className="min-h-[100px] resize-none"
                            required
                            minLength={3}
                        />
                        <p className="text-xs text-muted-foreground">
                            Mínimo 3 caracteres. Sé específico para mejores resultados.
                        </p>
                    </div>

                    {/* Platform */}
                    <div className="space-y-2">
                        <label className="text-sm font-medium">📱 Plataforma</label>
                        <PlatformSelector value={platform} onChange={setPlatform} />
                    </div>

                    {/* Languages */}
                    <div className="space-y-2">
                        <label className="text-sm font-medium">🌐 Idiomas</label>
                        <LanguageSelector value={languages} onChange={setLanguages} />
                    </div>

                    {/* Audience */}
                    <div className="space-y-2">
                        <label className="text-sm font-medium">👥 Audiencia</label>
                        <Input
                            value={audience}
                            onChange={(e) => setAudience(e.target.value)}
                            placeholder="Ej: founders, developers, managers..."
                        />
                    </div>

                    {/* Advanced Options Toggle */}
                    <button
                        type="button"
                        onClick={() => setShowAdvanced(!showAdvanced)}
                        className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground transition-colors"
                    >
                        <Settings2 className="h-4 w-4" />
                        Opciones avanzadas
                        <span className="text-xs">({showAdvanced ? 'ocultar' : 'mostrar'})</span>
                    </button>

                    {/* Advanced Options */}
                    {showAdvanced && (
                        <div className="space-y-3 p-4 rounded-lg bg-muted/50 border">
                            <label className="flex items-center gap-3 cursor-pointer">
                                <input
                                    type="checkbox"
                                    checked={useRag}
                                    onChange={(e) => setUseRag(e.target.checked)}
                                    className="h-4 w-4 rounded border-input"
                                />
                                <div>
                                    <span className="text-sm font-medium">Usar RAG</span>
                                    <p className="text-xs text-muted-foreground">
                                        Buscar ejemplos similares exitosos para inspiración
                                    </p>
                                </div>
                            </label>

                            <label className="flex items-center gap-3 cursor-pointer">
                                <input
                                    type="checkbox"
                                    checked={checkQuality}
                                    onChange={(e) => setCheckQuality(e.target.checked)}
                                    className="h-4 w-4 rounded border-input"
                                />
                                <div>
                                    <span className="text-sm font-medium">Validar calidad</span>
                                    <p className="text-xs text-muted-foreground">
                                        Analizar el contenido generado y dar puntuación
                                    </p>
                                </div>
                            </label>

                            <label className="flex items-center gap-3 cursor-pointer">
                                <input
                                    type="checkbox"
                                    checked={autoImprove}
                                    onChange={(e) => setAutoImprove(e.target.checked)}
                                    className="h-4 w-4 rounded border-input"
                                />
                                <div>
                                    <span className="text-sm font-medium">Auto-mejorar</span>
                                    <p className="text-xs text-muted-foreground">
                                        Regenerar automáticamente si no pasa calidad
                                    </p>
                                </div>
                            </label>
                        </div>
                    )}

                    {/* Selection Summary */}
                    {topic.trim() && (
                        <div className="p-3 rounded-lg bg-primary/5 border border-primary/20 space-y-2">
                            <p className="text-xs font-medium text-primary">📋 Resumen de generación:</p>
                            <div className="flex flex-wrap gap-2 text-xs">
                                <span className="px-2 py-1 rounded bg-background border">
                                    📱 {PLATFORMS.find(p => p.value === platform)?.label}
                                </span>
                                <span className="px-2 py-1 rounded bg-background border">
                                    🌐 {languages.map(l => LANGUAGES.find(lang => lang.value === l)?.flag).join(' ')} ({languages.length} idiomas)
                                </span>
                                <span className="px-2 py-1 rounded bg-background border">
                                    👥 {audience || 'Sin especificar'}
                                </span>
                            </div>
                        </div>
                    )}

                    {/* Submit Button */}
                    <Button
                        type="submit"
                        size="lg"
                        className="w-full"
                        disabled={!topic.trim() || isLoading}
                        loading={isLoading}
                    >
                        {isLoading ? (
                            'Generando contenido...'
                        ) : (
                            <>
                                <Sparkles className="h-4 w-4" />
                                Generar Contenido
                            </>
                        )}
                    </Button>
                </form>
            </CardContent>
        </Card>
    )
}
