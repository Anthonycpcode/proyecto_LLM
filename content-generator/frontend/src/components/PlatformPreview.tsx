import { useRef, useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
    Heart,
    MessageCircle,
    Share2,
    Send,
    Bookmark,
    MoreHorizontal,
    ThumbsUp,
    Repeat2,
    Eye,
    Image as ImageIcon,
    Download,
    Loader2
} from 'lucide-react'
import { cn } from '@/lib/utils'
import type { Platform } from '@/api/types'
import { toPng, toJpeg } from 'html-to-image'
import { toast } from 'sonner'

interface PlatformPreviewProps {
    content: string
    platform: Platform
    className?: string
    imageUrl?: string | null
}

// LinkedIn Preview
function LinkedInPreview({ content, imageUrl }: { content: string; imageUrl?: string | null }) {
    const isGradient = imageUrl?.startsWith('linear-gradient')

    return (
        <div className="bg-white dark:bg-zinc-900 rounded-lg border border-gray-200 dark:border-zinc-700 shadow-sm max-w-[550px] mx-auto">
            {/* Header */}
            <div className="p-4 flex items-start gap-3">
                <div className="h-12 w-12 rounded-full bg-gradient-to-br from-blue-500 to-blue-600 flex items-center justify-center text-white font-bold text-lg shadow-md">
                    U
                </div>
                <div className="flex-1">
                    <div className="font-semibold text-sm text-gray-900 dark:text-gray-100">Tu Nombre</div>
                    <div className="text-xs text-gray-600 dark:text-gray-400">Tu título profesional</div>
                    <div className="text-xs text-gray-500 dark:text-gray-500 flex items-center gap-1">
                        <span>Ahora</span>
                        <span>•</span>
                        <span>🌐</span>
                    </div>
                </div>
                <button className="text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200">
                    <MoreHorizontal className="h-5 w-5" />
                </button>
            </div>

            {/* Content */}
            <div className="px-4 pb-3">
                <div className="text-sm text-gray-800 dark:text-gray-200 whitespace-pre-wrap leading-relaxed">
                    {content.length > 500 ? (
                        <>
                            {content.slice(0, 500)}...
                            <button className="text-blue-600 dark:text-blue-400 hover:underline ml-1">ver más</button>
                        </>
                    ) : content}
                </div>
            </div>

            {/* Image (optional for LinkedIn) */}
            {imageUrl && (
                <div
                    className="aspect-video w-full flex items-center justify-center overflow-hidden"
                    style={isGradient && imageUrl ? { background: imageUrl } : undefined}
                >
                    {!isGradient && (
                        <img
                            src={imageUrl}
                            alt="Post image"
                            className="w-full h-full object-cover"
                        />
                    )}
                    {isGradient && (
                        <div className="text-white/80 text-center p-4">
                            <ImageIcon className="h-8 w-8 mx-auto mb-2" />
                            <span className="text-sm">Fondo de gradiente</span>
                        </div>
                    )}
                </div>
            )}

            {/* Stats */}
            <div className="px-4 py-2 flex items-center justify-between text-xs text-gray-500 dark:text-gray-400 border-t border-gray-200 dark:border-zinc-700">
                <div className="flex items-center gap-1">
                    <span className="flex -space-x-1">
                        <span className="h-4 w-4 rounded-full bg-blue-500 border-2 border-white dark:border-zinc-900 flex items-center justify-center">
                            <ThumbsUp className="h-2 w-2 text-white" />
                        </span>
                        <span className="h-4 w-4 rounded-full bg-red-500 border-2 border-white dark:border-zinc-900 flex items-center justify-center">
                            <Heart className="h-2 w-2 text-white" />
                        </span>
                    </span>
                    <span>128</span>
                </div>
                <div className="flex gap-3">
                    <span>24 comentarios</span>
                    <span>8 compartidos</span>
                </div>
            </div>

            {/* Actions */}
            <div className="px-4 py-2 border-t border-gray-200 dark:border-zinc-700 flex justify-around">
                {[
                    { icon: ThumbsUp, label: 'Recomendar' },
                    { icon: MessageCircle, label: 'Comentar' },
                    { icon: Repeat2, label: 'Compartir' },
                    { icon: Send, label: 'Enviar' },
                ].map(({ icon: Icon, label }) => (
                    <button
                        key={label}
                        className="flex items-center gap-1 text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-100 hover:bg-gray-100 dark:hover:bg-zinc-800 py-2 px-3 rounded transition-colors"
                    >
                        <Icon className="h-4 w-4" />
                        <span className="text-xs font-medium">{label}</span>
                    </button>
                ))}
            </div>
        </div>
    )
}

// Twitter/X Preview
function TwitterPreview({ content, imageUrl }: { content: string; imageUrl?: string | null }) {
    const truncated = content.length > 280
    const displayContent = truncated ? content.slice(0, 280) : content
    const isGradient = imageUrl?.startsWith('linear-gradient')

    return (
        <div className="bg-white dark:bg-zinc-900 rounded-xl border border-gray-200 dark:border-zinc-700 max-w-[550px] mx-auto">
            {/* Header */}
            <div className="p-4 flex gap-3">
                <div className="h-10 w-10 rounded-full bg-gradient-to-br from-zinc-600 to-zinc-800 dark:from-zinc-400 dark:to-zinc-600 flex items-center justify-center text-white dark:text-zinc-900 font-bold shadow-md">
                    U
                </div>
                <div className="flex-1">
                    <div className="flex items-center gap-1">
                        <span className="font-bold text-sm text-gray-900 dark:text-gray-100">Tu Nombre</span>
                        <span className="text-gray-500 dark:text-gray-400 text-sm">@tunombre</span>
                        <span className="text-gray-500 dark:text-gray-400 text-sm">· 1m</span>
                    </div>

                    {/* Content */}
                    <div className="text-sm mt-1 text-gray-800 dark:text-gray-200 whitespace-pre-wrap">
                        {displayContent}
                        {truncated && (
                            <span className="text-red-500 dark:text-red-400 font-medium"> [{content.length}/280 ⚠️]</span>
                        )}
                    </div>

                    {/* Image */}
                    {imageUrl && (
                        <div
                            className="mt-3 rounded-xl overflow-hidden aspect-video flex items-center justify-center border border-gray-200 dark:border-zinc-700"
                            style={isGradient && imageUrl ? { background: imageUrl } : undefined}
                        >
                            {!isGradient && (
                                <img
                                    src={imageUrl}
                                    alt="Post image"
                                    className="w-full h-full object-cover"
                                />
                            )}
                        </div>
                    )}

                    {/* Actions */}
                    <div className="flex justify-between mt-3 max-w-[425px] text-gray-500 dark:text-gray-400">
                        {[
                            { icon: MessageCircle, count: '12' },
                            { icon: Repeat2, count: '8' },
                            { icon: Heart, count: '64' },
                            { icon: Eye, count: '1.2K' },
                            { icon: Bookmark, count: '' },
                            { icon: Share2, count: '' },
                        ].map(({ icon: Icon, count }, i) => (
                            <button
                                key={i}
                                className="flex items-center gap-1 hover:text-blue-500 dark:hover:text-blue-400 transition-colors"
                            >
                                <Icon className="h-4 w-4" />
                                {count && <span className="text-xs">{count}</span>}
                            </button>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    )
}

// Instagram Preview
function InstagramPreview({ content, imageUrl }: { content: string; imageUrl?: string | null }) {
    const isGradient = imageUrl?.startsWith('linear-gradient')

    return (
        <div className="bg-white dark:bg-zinc-900 rounded-lg border border-gray-200 dark:border-zinc-700 max-w-[470px] mx-auto">
            {/* Header */}
            <div className="p-3 flex items-center gap-3 border-b border-gray-200 dark:border-zinc-700">
                <div className="h-8 w-8 rounded-full bg-gradient-to-br from-purple-500 via-pink-500 to-orange-500 p-[2px] shadow-md">
                    <div className="h-full w-full rounded-full bg-white dark:bg-zinc-900 flex items-center justify-center">
                        <span className="text-xs font-bold text-gray-900 dark:text-gray-100">U</span>
                    </div>
                </div>
                <span className="font-semibold text-sm text-gray-900 dark:text-gray-100 flex-1">tunombre</span>
                <button className="text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200">
                    <MoreHorizontal className="h-5 w-5" />
                </button>
            </div>

            {/* Image - Required for Instagram */}
            <div
                className="aspect-square flex items-center justify-center overflow-hidden"
                style={isGradient && imageUrl ? { background: imageUrl } : undefined}
            >
                {imageUrl && !isGradient ? (
                    <img
                        src={imageUrl}
                        alt="Post image"
                        className="w-full h-full object-cover"
                    />
                ) : !imageUrl ? (
                    <div className="bg-gradient-to-br from-purple-100 to-pink-100 dark:from-purple-900/30 dark:to-pink-900/30 w-full h-full flex items-center justify-center">
                        <div className="text-center text-gray-500 dark:text-gray-400">
                            <div className="text-4xl mb-2">📸</div>
                            <div className="text-sm font-medium">Selecciona una imagen</div>
                            <div className="text-xs mt-1">para ver el preview completo</div>
                        </div>
                    </div>
                ) : (
                    <div className="w-full h-full flex items-center justify-center text-white/80">
                        <ImageIcon className="h-12 w-12" />
                    </div>
                )}
            </div>

            {/* Actions */}
            <div className="p-3 flex items-center justify-between">
                <div className="flex gap-4">
                    <Heart className="h-6 w-6 text-gray-800 dark:text-gray-200 hover:text-red-500 dark:hover:text-red-400 cursor-pointer transition-colors" />
                    <MessageCircle className="h-6 w-6 text-gray-800 dark:text-gray-200 hover:text-blue-500 dark:hover:text-blue-400 cursor-pointer transition-colors" />
                    <Send className="h-6 w-6 text-gray-800 dark:text-gray-200 hover:text-blue-500 dark:hover:text-blue-400 cursor-pointer transition-colors" />
                </div>
                <Bookmark className="h-6 w-6 text-gray-800 dark:text-gray-200 hover:text-gray-600 dark:hover:text-gray-400 cursor-pointer transition-colors" />
            </div>

            {/* Likes */}
            <div className="px-3 pb-1">
                <span className="font-semibold text-sm text-gray-900 dark:text-gray-100">1,234 Me gusta</span>
            </div>

            {/* Caption */}
            <div className="px-3 pb-3">
                <div className="text-sm text-gray-800 dark:text-gray-200">
                    <span className="font-semibold text-gray-900 dark:text-gray-100">tunombre</span>{' '}
                    <span className="whitespace-pre-wrap">
                        {content.length > 200 ? (
                            <>
                                {content.slice(0, 200)}...
                                <button className="text-gray-500 dark:text-gray-400 ml-1 hover:text-gray-700 dark:hover:text-gray-300">más</button>
                            </>
                        ) : content}
                    </span>
                </div>
                <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                    Ver los 48 comentarios
                </div>
                <div className="text-[10px] text-gray-400 dark:text-gray-500 mt-1 uppercase tracking-wide">
                    Hace 2 horas
                </div>
            </div>
        </div>
    )
}

export function PlatformPreview({ content, platform, className, imageUrl }: PlatformPreviewProps) {
    const previewRef = useRef<HTMLDivElement>(null)
    const [isExporting, setIsExporting] = useState(false)

    const handleExport = async (format: 'png' | 'jpg') => {
        if (!previewRef.current) return

        setIsExporting(true)
        try {
            const exportFn = format === 'png' ? toPng : toJpeg
            const dataUrl = await exportFn(previewRef.current, {
                quality: 0.95,
                pixelRatio: 2,
                backgroundColor: format === 'jpg' ? '#ffffff' : undefined,
            })

            // Create download link
            const link = document.createElement('a')
            link.download = `post-${platform}-${Date.now()}.${format}`
            link.href = dataUrl
            link.click()

            toast.success(`Imagen exportada como ${format.toUpperCase()}`)
        } catch (error) {
            console.error('Export error:', error)
            toast.error('Error al exportar la imagen')
        } finally {
            setIsExporting(false)
        }
    }

    if (!content) return null

    return (
        <Card className={cn('overflow-hidden', className)}>
            <CardHeader className="pb-3">
                <CardTitle className="text-lg flex items-center justify-between">
                    <span>👁️ Vista Previa</span>
                    <div className="flex items-center gap-2">
                        <div className="flex gap-1">
                            <Button
                                variant="outline"
                                size="sm"
                                onClick={() => handleExport('png')}
                                disabled={isExporting}
                                className="h-7 px-2 text-xs"
                            >
                                {isExporting ? (
                                    <Loader2 className="h-3 w-3 animate-spin" />
                                ) : (
                                    <>
                                        <Download className="h-3 w-3" />
                                        PNG
                                    </>
                                )}
                            </Button>
                            <Button
                                variant="outline"
                                size="sm"
                                onClick={() => handleExport('jpg')}
                                disabled={isExporting}
                                className="h-7 px-2 text-xs"
                            >
                                {isExporting ? (
                                    <Loader2 className="h-3 w-3 animate-spin" />
                                ) : (
                                    <>
                                        <Download className="h-3 w-3" />
                                        JPG
                                    </>
                                )}
                            </Button>
                        </div>
                        <Badge variant="outline">
                            {platform === 'linkedin' && '💼 LinkedIn'}
                            {platform === 'twitter' && '𝕏 Twitter'}
                            {platform === 'instagram' && '📸 Instagram'}
                        </Badge>
                    </div>
                </CardTitle>
            </CardHeader>
            <CardContent className="bg-muted/30 p-4">
                <div ref={previewRef}>
                    {platform === 'linkedin' && <LinkedInPreview content={content} imageUrl={imageUrl} />}
                    {platform === 'twitter' && <TwitterPreview content={content} imageUrl={imageUrl} />}
                    {platform === 'instagram' && <InstagramPreview content={content} imageUrl={imageUrl} />}
                </div>
            </CardContent>
        </Card>
    )
}
