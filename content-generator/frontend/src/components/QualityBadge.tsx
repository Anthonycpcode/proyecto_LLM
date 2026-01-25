import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import {
    CheckCircle2,
    XCircle,
    AlertTriangle,
    Lightbulb,
    TrendingUp,
    Target,
    Sparkles,
    Award,
    FileCheck,
    MessageSquare
} from 'lucide-react'
import { cn } from '@/lib/utils'
import type { QualityReport } from '@/api/types'

interface QualityBadgeProps {
    quality: QualityReport | null
}

export function QualityBadge({ quality }: QualityBadgeProps) {
    if (!quality) return null

    const getVariant = (score: number) => {
        if (score >= 8) return 'success'
        if (score >= 6) return 'warning'
        return 'destructive'
    }

    const getIcon = (score: number) => {
        if (score >= 8) return <CheckCircle2 className="h-3 w-3" />
        if (score >= 6) return <AlertTriangle className="h-3 w-3" />
        return <XCircle className="h-3 w-3" />
    }

    return (
        <Badge
            variant={getVariant(quality.score) as 'success' | 'warning' | 'destructive'}
            className="gap-1"
        >
            {getIcon(quality.score)}
            {quality.score.toFixed(1)}/10
        </Badge>
    )
}

interface QualityDetailsProps {
    quality: QualityReport
}

// Función para limpiar items con artefactos de markdown
function cleanListItems(items: string[]): string[] {
    const invalidPatterns = [
        /^[\*\-_]+$/,           // Solo asteriscos, guiones o underscores
        /^[\|\-\s]+$/,          // Separadores de tabla markdown
        /^(Problema|Descripción|Mejora|Issue|Description|Suggestion|Sugerencia)s?:?$/i,  // Headers
        /^\d+\.?\s*$/,          // Solo números
        /^(ISSUES|SUGGESTIONS|SCORE|ENGAGEMENT|En general|Overall):?\s*$/i,  // Labels
        /^(bajo|medio|alto|low|medium|high)\s*$/i,  // Solo niveles
    ]

    return items
        .map(item => item.trim())
        .filter(item => {
            // Filtrar items vacíos o muy cortos
            if (!item || item.length < 8) return false

            // Verificar contra patrones inválidos
            for (const pattern of invalidPatterns) {
                if (pattern.test(item)) return false
            }

            return true
        })
        .map(item => {
            // Limpiar asteriscos al inicio/final
            item = item.replace(/^[\*\s]+|[\*\s]+$/g, '')
            // Limpiar prefijos de lista numerada o con guiones
            item = item.replace(/^[\d\.\-\*]+\s*/, '')
            // Limpiar prefijos como "ISSUES:", "SUGGESTIONS:", etc
            item = item.replace(/^(ISSUES|SUGGESTIONS|SCORE|ENGAGEMENT):\s*/i, '')
            return item
        })
        .filter(item => item.length >= 8)
}

export function QualityDetails({ quality }: QualityDetailsProps) {
    const scorePercentage = (quality.score / 10) * 100

    const getScoreColor = (score: number) => {
        if (score >= 8) return 'text-green-600 dark:text-green-400'
        if (score >= 6) return 'text-yellow-600 dark:text-yellow-400'
        return 'text-red-600 dark:text-red-400'
    }

    const getScoreGradient = (score: number) => {
        if (score >= 8) return 'from-green-500 via-emerald-400 to-green-600'
        if (score >= 6) return 'from-yellow-500 via-amber-400 to-orange-500'
        return 'from-red-500 via-rose-400 to-red-600'
    }

    const getScoreShadow = (score: number) => {
        if (score >= 8) return 'shadow-[0_0_20px_rgba(34,197,94,0.5)] dark:shadow-[0_0_25px_rgba(34,197,94,0.6)]'
        if (score >= 6) return 'shadow-[0_0_20px_rgba(234,179,8,0.5)] dark:shadow-[0_0_25px_rgba(234,179,8,0.6)]'
        return 'shadow-[0_0_20px_rgba(239,68,68,0.5)] dark:shadow-[0_0_25px_rgba(239,68,68,0.6)]'
    }

    const getScoreRing = (score: number) => {
        if (score >= 8) return 'ring-green-500/40 dark:ring-green-400/50'
        if (score >= 6) return 'ring-yellow-500/40 dark:ring-yellow-400/50'
        return 'ring-red-500/40 dark:ring-red-400/50'
    }

    const getScoreBorder = (score: number) => {
        if (score >= 8) return 'border-green-200 dark:border-green-800'
        if (score >= 6) return 'border-yellow-200 dark:border-yellow-800'
        return 'border-red-200 dark:border-red-800'
    }

    const getScoreLabel = (score: number) => {
        if (score >= 9) return 'Excelente'
        if (score >= 8) return 'Muy Bueno'
        if (score >= 7) return 'Bueno'
        if (score >= 6) return 'Aceptable'
        if (score >= 5) return 'Mejorable'
        return 'Necesita Trabajo'
    }

    return (
        <Card className="border-2 border-dashed">
            <CardHeader className="pb-2">
                <CardTitle className="text-base flex items-center gap-2">
                    <Award className="h-5 w-5 text-primary" />
                    Análisis de Calidad
                </CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
                {/* Score principal */}
                <div className="flex items-center gap-6">
                    {/* Círculo de puntuación mejorado */}
                    <div className="relative">
                        {/* Anillo exterior con glow */}
                        <div className={cn(
                            "h-24 w-24 rounded-full flex items-center justify-center",
                            "bg-gradient-to-br p-1",
                            "ring-4",
                            getScoreGradient(quality.score),
                            getScoreShadow(quality.score),
                            getScoreRing(quality.score)
                        )}>
                            {/* Círculo interior */}
                            <div className={cn(
                                "h-full w-full rounded-full flex flex-col items-center justify-center",
                                "bg-gray-50 dark:bg-slate-900",
                                "border-2",
                                getScoreBorder(quality.score)
                            )}>
                                <span className={cn(
                                    "text-3xl font-bold tracking-tight",
                                    getScoreColor(quality.score)
                                )}>
                                    {quality.score.toFixed(1)}
                                </span>
                                <span className="text-xs font-medium text-gray-500 dark:text-gray-400">/10</span>
                            </div>
                        </div>
                        {/* Badge de aprobado */}
                        {quality.passed && (
                            <div className={cn(
                                "absolute -top-1 -right-1",
                                "bg-green-500 text-white rounded-full p-1.5",
                                "shadow-lg shadow-green-500/40 dark:shadow-green-500/60",
                                "ring-2 ring-gray-50 dark:ring-slate-900"
                            )}>
                                <CheckCircle2 className="h-4 w-4" />
                            </div>
                        )}
                    </div>

                    {/* Info de puntuación */}
                    <div className="flex-1 space-y-2">
                        <div className="flex items-center justify-between">
                            <span className="font-semibold text-gray-900 dark:text-gray-100">{getScoreLabel(quality.score)}</span>
                            <Badge variant={quality.passed ? 'success' : 'destructive'}>
                                {quality.passed ? '✓ Aprobado' : '✗ No Aprobado'}
                            </Badge>
                        </div>
                        <Progress value={scorePercentage} className="h-2.5" />
                        <p className="text-sm text-gray-00 dark:text-gray-400">
                            {quality.passed
                                ? 'El contenido cumple con los estándares de calidad'
                                : 'El contenido necesita mejoras para cumplir estándares'
                            }
                        </p>
                    </div>
                </div>

                {/* 3 Secciones: Problemas, Sugerencias y Conclusiones */}
                <div className="space-y-4">
                    {/* Sección 1: Problemas */}
                    {(() => {
                        const cleanedIssues = cleanListItems(quality.issues)
                        return (
                            <div className="space-y-2">
                                <h4 className="text-sm font-medium flex items-center gap-2 text-destructive">
                                    <XCircle className="h-4 w-4" />
                                    Problemas Detectados
                                    <Badge variant="outline" className="ml-auto text-xs">
                                        {cleanedIssues.length}
                                    </Badge>
                                </h4>
                                {cleanedIssues.length > 0 ? (
                                    <div className="space-y-1.5 pl-6">
                                        {cleanedIssues.map((issue, i) => (
                                            <div
                                                key={i}
                                                className="flex items-start gap-2 p-2 rounded-md bg-destructive/10 border border-destructive/20 text-sm"
                                            >
                                                <AlertTriangle className="h-4 w-4 text-destructive shrink-0 mt-0.5" />
                                                <span className="text-destructive/90">{issue}</span>
                                            </div>
                                        ))}
                                    </div>
                                ) : (
                                    <div className="pl-6">
                                        <p className="text-sm text-muted-foreground italic flex items-center gap-2">
                                            <CheckCircle2 className="h-4 w-4 text-green-500" />
                                            No se detectaron problemas
                                        </p>
                                    </div>
                                )}
                            </div>
                        )
                    })()}

                    {/* Sección 2: Sugerencias */}
                    {(() => {
                        const cleanedSuggestions = cleanListItems(quality.suggestions)
                        return (
                            <div className="space-y-2">
                                <h4 className="text-sm font-medium flex items-center gap-2 text-primary">
                                    <Lightbulb className="h-4 w-4" />
                                    Recomendaciones
                                    <Badge variant="outline" className="ml-auto text-xs">
                                        {cleanedSuggestions.length}
                                    </Badge>
                                </h4>
                                {cleanedSuggestions.length > 0 ? (
                                    <div className="space-y-1.5 pl-6">
                                        {cleanedSuggestions.map((suggestion, i) => (
                                            <div
                                                key={i}
                                                className="flex items-start gap-2 p-2 rounded-md bg-primary/10 border border-primary/20 text-sm"
                                            >
                                                <Sparkles className="h-4 w-4 text-primary shrink-0 mt-0.5" />
                                                <span className="text-primary/90">{suggestion}</span>
                                            </div>
                                        ))}
                                    </div>
                                ) : (
                                    <div className="pl-6">
                                        <p className="text-sm text-muted-foreground italic flex items-center gap-2">
                                            <CheckCircle2 className="h-4 w-4 text-green-500" />
                                            Sin recomendaciones adicionales
                                        </p>
                                    </div>
                                )}
                            </div>
                        )
                    })()}

                    {/* Sección 3: Conclusiones */}
                    {(() => {
                        const cleanedConclusions = cleanListItems(quality.conclusions || [])
                        return (
                            <div className="space-y-2">
                                <h4 className="text-sm font-medium flex items-center gap-2 text-emerald-600 dark:text-emerald-400">
                                    <FileCheck className="h-4 w-4" />
                                    Conclusiones
                                    <Badge variant="outline" className="ml-auto text-xs">
                                        {cleanedConclusions.length}
                                    </Badge>
                                </h4>
                                {cleanedConclusions.length > 0 ? (
                                    <div className="space-y-1.5 pl-6">
                                        {cleanedConclusions.map((conclusion, i) => (
                                            <div
                                                key={i}
                                                className="flex items-start gap-2 p-2 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-sm"
                                            >
                                                <MessageSquare className="h-4 w-4 text-emerald-600 dark:text-emerald-400 shrink-0 mt-0.5" />
                                                <span className="text-emerald-700 dark:text-emerald-300">{conclusion}</span>
                                            </div>
                                        ))}
                                    </div>
                                ) : (
                                    <div className="pl-6">
                                        <p className="text-sm text-muted-foreground italic flex items-center gap-2">
                                            <Target className="h-4 w-4 text-muted-foreground" />
                                            Analizando conclusiones...
                                        </p>
                                    </div>
                                )}
                            </div>
                        )
                    })()}
                </div>

                {/* Mensaje de éxito si todo está perfecto */}
                {cleanListItems(quality.issues).length === 0 &&
                    cleanListItems(quality.suggestions).length === 0 &&
                    cleanListItems(quality.conclusions || []).length > 0 && (
                        <div className="flex items-center gap-3 p-4 rounded-lg bg-green-500/10 border border-green-500/20">
                            <div className="h-10 w-10 rounded-full bg-green-500/20 flex items-center justify-center">
                                <Target className="h-5 w-5 text-green-500" />
                            </div>
                            <div>
                                <p className="font-medium text-green-700 dark:text-green-400">
                                    ¡Contenido de alta calidad!
                                </p>
                                <p className="text-sm text-green-600/80 dark:text-green-400/80">
                                    No se detectaron problemas ni áreas de mejora
                                </p>
                            </div>
                        </div>
                    )}

                {/* Indicadores de métricas */}
                <div className="grid grid-cols-3 gap-3 pt-2 border-t border-gray-200 dark:border-gray-700">
                    <div className="text-center p-2 rounded-lg bg-blue-50 dark:bg-blue-950/30 border border-blue-100 dark:border-blue-900/50">
                        <TrendingUp className="h-4 w-4 mx-auto text-blue-500 dark:text-blue-400 mb-1" />
                        <p className="text-xs text-gray-500 dark:text-gray-400">Engagement</p>
                        <p className="font-semibold text-sm text-gray-800 dark:text-gray-200">
                            {quality.score >= 8 ? 'Alto' : quality.score >= 6 ? 'Medio' : 'Bajo'}
                        </p>
                    </div>
                    <div className="text-center p-2 rounded-lg bg-purple-50 dark:bg-purple-950/30 border border-purple-100 dark:border-purple-900/50">
                        <Target className="h-4 w-4 mx-auto text-purple-500 dark:text-purple-400 mb-1" />
                        <p className="text-xs text-gray-500 dark:text-gray-400">Claridad</p>
                        <p className="font-semibold text-sm text-gray-800 dark:text-gray-200">
                            {quality.issues.length === 0 ? 'Óptima' : 'Mejorable'}
                        </p>
                    </div>
                    <div className="text-center p-2 rounded-lg bg-yellow-50 dark:bg-yellow-950/30 border border-yellow-100 dark:border-yellow-900/50">
                        <Sparkles className="h-4 w-4 mx-auto text-yellow-500 dark:text-yellow-400 mb-1" />
                        <p className="text-xs text-gray-500 dark:text-gray-400">Creatividad</p>
                        <p className="font-semibold text-sm text-gray-800 dark:text-gray-200">
                            {quality.score >= 7 ? 'Buena' : 'Regular'}
                        </p>
                    </div>
                </div>
            </CardContent>
        </Card>
    )
}
