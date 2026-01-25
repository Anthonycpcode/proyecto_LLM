import { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Tabs, TabsList, TabsTrigger, TabsContent } from '@/components/ui/tabs'
import { Badge } from '@/components/ui/badge'
import { QualityBadge, QualityDetails } from './QualityBadge'
import { PlatformPreview } from './PlatformPreview'
import { ImageSelector } from './ImageSelector'
import { Copy, Check, RefreshCw, Clock, Database, Eye, EyeOff, Image as ImageIcon } from 'lucide-react'
import { copyToClipboard } from '@/lib/utils'
import type { ContentGenerateResponse, Platform } from '@/api/types'
import { LANGUAGES } from '@/api/types'
import { toast } from 'sonner'

interface PostPreviewProps {
    result: ContentGenerateResponse
    onRegenerate?: () => void
    isRegenerating?: boolean
}

export function PostPreview({ result, onRegenerate, isRegenerating }: PostPreviewProps) {
    const [copiedLang, setCopiedLang] = useState<string | null>(null)
    const [showPreview, setShowPreview] = useState(true)
    const [showImageSelector, setShowImageSelector] = useState(false)
    const [selectedImage, setSelectedImage] = useState<string | null>(null)
    const languages = Object.keys(result.posts)
    const [activeTab, setActiveTab] = useState(languages[0] || 'es')

    const handleCopy = async (lang: string) => {
        const content = result.posts[lang]
        if (content) {
            await copyToClipboard(content)
            setCopiedLang(lang)
            toast.success('¡Copiado al portapapeles!')
            setTimeout(() => setCopiedLang(null), 2000)
        }
    }

    const getLanguageInfo = (code: string) => {
        return LANGUAGES.find((l) => l.value === code) || { flag: '🌐', label: code }
    }

    return (
        <Card className="animate-fade-in">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-lg font-semibold">
                    📄 Contenido Generado
                </CardTitle>
                <div className="flex items-center gap-2">
                    <QualityBadge quality={result.quality} />
                    <Badge variant="outline" className="gap-1">
                        <Clock className="h-3 w-3" />
                        {(result.generation_time_ms / 1000).toFixed(1)}s
                    </Badge>
                    {result.rag_examples_count > 0 && (
                        <Badge variant="secondary" className="gap-1">
                            <Database className="h-3 w-3" />
                            {result.rag_examples_count} ejemplos
                        </Badge>
                    )}
                </div>
            </CardHeader>

            <CardContent className="space-y-4">
                <Tabs value={activeTab} onValueChange={setActiveTab}>
                    <div className="flex items-center justify-between flex-wrap gap-2">
                        <TabsList>
                            {languages.map((lang) => {
                                const info = getLanguageInfo(lang)
                                return (
                                    <TabsTrigger key={lang} value={lang}>
                                        {info.flag} {info.label}
                                    </TabsTrigger>
                                )
                            })}
                        </TabsList>

                        <div className="flex gap-2 flex-wrap">
                            <Button
                                variant={showImageSelector ? "default" : "outline"}
                                size="sm"
                                onClick={() => setShowImageSelector(!showImageSelector)}
                            >
                                <ImageIcon className="h-4 w-4" />
                                {selectedImage ? 'Imagen ✓' : 'Imagen'}
                            </Button>
                            <Button
                                variant="outline"
                                size="sm"
                                onClick={() => setShowPreview(!showPreview)}
                            >
                                {showPreview ? (
                                    <>
                                        <EyeOff className="h-4 w-4" />
                                        Ocultar
                                    </>
                                ) : (
                                    <>
                                        <Eye className="h-4 w-4" />
                                        Preview
                                    </>
                                )}
                            </Button>
                            <Button
                                variant="outline"
                                size="sm"
                                onClick={() => handleCopy(activeTab)}
                            >
                                {copiedLang === activeTab ? (
                                    <>
                                        <Check className="h-4 w-4" />
                                        Copiado
                                    </>
                                ) : (
                                    <>
                                        <Copy className="h-4 w-4" />
                                        Copiar
                                    </>
                                )}
                            </Button>
                            {onRegenerate && (
                                <Button
                                    variant="outline"
                                    size="sm"
                                    onClick={onRegenerate}
                                    disabled={isRegenerating}
                                >
                                    <RefreshCw className={`h-4 w-4 ${isRegenerating ? 'animate-spin' : ''}`} />
                                    Regenerar
                                </Button>
                            )}
                        </div>
                    </div>

                    {/* Image Selector */}
                    {showImageSelector && (
                        <div className="mt-4 p-4 rounded-lg border bg-muted/30 animate-fade-in">
                            <h4 className="text-sm font-medium mb-3 flex items-center gap-2">
                                <ImageIcon className="h-4 w-4" />
                                Seleccionar imagen para el preview
                            </h4>
                            <ImageSelector
                                value={selectedImage}
                                onChange={setSelectedImage}
                            />
                        </div>
                    )}

                    {languages.map((lang) => (
                        <TabsContent key={lang} value={lang}>
                            <div className="relative">
                                <div className="rounded-lg border bg-muted/50 p-4 min-h-[200px] whitespace-pre-wrap text-sm">
                                    {result.posts[lang]}
                                </div>
                                <div className="absolute bottom-2 right-2 text-xs text-muted-foreground">
                                    {result.posts[lang]?.length || 0} caracteres
                                </div>
                            </div>
                        </TabsContent>
                    ))}
                </Tabs>

                {/* Platform Preview */}
                {showPreview && result.posts[activeTab] && (
                    <PlatformPreview
                        content={result.posts[activeTab]}
                        platform={result.platform as Platform}
                        imageUrl={selectedImage}
                        className="mt-4"
                    />
                )}

                {result.quality && (
                    <div className="pt-4">
                        <QualityDetails quality={result.quality} />
                    </div>
                )}

                {result.warnings.length > 0 && (
                    <Card className="border-yellow-500/50 bg-yellow-500/5">
                        <CardContent className="pt-4">
                            <div className="flex items-start gap-3">
                                <div className="h-8 w-8 rounded-full bg-yellow-500/20 flex items-center justify-center shrink-0">
                                    <span className="text-yellow-600">⚠️</span>
                                </div>
                                <div className="flex-1">
                                    <h4 className="font-medium text-yellow-700 dark:text-yellow-400 mb-2">
                                        Advertencias ({result.warnings.length})
                                    </h4>
                                    <ul className="space-y-1.5">
                                        {result.warnings.map((warning, i) => (
                                            <li
                                                key={i}
                                                className="flex items-start gap-2 text-sm text-yellow-600/90 dark:text-yellow-400/90"
                                            >
                                                <span className="text-yellow-500 mt-0.5">•</span>
                                                {warning}
                                            </li>
                                        ))}
                                    </ul>
                                </div>
                            </div>
                        </CardContent>
                    </Card>
                )}
            </CardContent>
        </Card>
    )
}
