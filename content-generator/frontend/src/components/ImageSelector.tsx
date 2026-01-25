import { useState, useRef } from 'react'
import { cn } from '@/lib/utils'
import {
    Image as ImageIcon,
    Upload,
    X,
    Check,
    Sparkles,
    Palette,
    Camera,
    Mountain,
    Coffee,
    Code2,
    Briefcase
} from 'lucide-react'
import { Button } from '@/components/ui/button'

interface ImageSelectorProps {
    value: string | null
    onChange: (imageUrl: string | null) => void
    className?: string
}

// Imágenes de stock predefinidas (usando placeholders de alta calidad)
const STOCK_IMAGES = [
    {
        id: 'tech',
        url: 'https://images.unsplash.com/photo-1518770660439-4636190af475?w=600&h=600&fit=crop',
        label: 'Tech',
        icon: Code2,
    },
    {
        id: 'business',
        url: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=600&h=600&fit=crop',
        label: 'Negocios',
        icon: Briefcase,
    },
    {
        id: 'nature',
        url: 'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&h=600&fit=crop',
        label: 'Naturaleza',
        icon: Mountain,
    },
    {
        id: 'coffee',
        url: 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=600&h=600&fit=crop',
        label: 'Lifestyle',
        icon: Coffee,
    },
    {
        id: 'creative',
        url: 'https://images.unsplash.com/photo-1541701494587-cb58502866ab?w=600&h=600&fit=crop',
        label: 'Creativo',
        icon: Palette,
    },
    {
        id: 'minimal',
        url: 'https://images.unsplash.com/photo-1557683316-973673bdar25?w=600&h=600&fit=crop',
        label: 'Minimal',
        icon: Sparkles,
    },
]

// Gradientes predefinidos para cuando no hay imagen
const GRADIENT_BACKGROUNDS = [
    {
        id: 'purple-pink',
        gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        label: 'Púrpura',
    },
    {
        id: 'blue-cyan',
        gradient: 'linear-gradient(135deg, #0093E9 0%, #80D0C7 100%)',
        label: 'Océano',
    },
    {
        id: 'orange-red',
        gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
        label: 'Atardecer',
    },
    {
        id: 'green-teal',
        gradient: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)',
        label: 'Naturaleza',
    },
    {
        id: 'dark',
        gradient: 'linear-gradient(135deg, #232526 0%, #414345 100%)',
        label: 'Oscuro',
    },
    {
        id: 'warm',
        gradient: 'linear-gradient(135deg, #f12711 0%, #f5af19 100%)',
        label: 'Cálido',
    },
]

export function ImageSelector({ value, onChange, className }: ImageSelectorProps) {
    const [activeTab, setActiveTab] = useState<'upload' | 'stock' | 'gradient'>('stock')
    const [isExpanded, setIsExpanded] = useState(false)
    const fileInputRef = useRef<HTMLInputElement>(null)

    const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0]
        if (file) {
            const reader = new FileReader()
            reader.onload = (event) => {
                onChange(event.target?.result as string)
            }
            reader.readAsDataURL(file)
        }
    }

    const isGradient = value?.startsWith('linear-gradient')

    return (
        <div className={cn('space-y-3', className)}>
            {/* Current selection preview */}
            <div className="flex items-center gap-3">
                <div
                    className="h-16 w-16 rounded-lg border-2 border-dashed border-border overflow-hidden flex items-center justify-center bg-muted/50 cursor-pointer hover:border-primary/50 transition-colors"
                    onClick={() => setIsExpanded(!isExpanded)}
                    style={isGradient && value ? { background: value } : undefined}
                >
                    {value && !isGradient ? (
                        <img
                            src={value}
                            alt="Selected"
                            className="h-full w-full object-cover"
                        />
                    ) : !isGradient ? (
                        <ImageIcon className="h-6 w-6 text-muted-foreground" />
                    ) : null}
                </div>
                <div className="flex-1">
                    <p className="text-sm font-medium">
                        {value ? 'Imagen seleccionada' : 'Sin imagen'}
                    </p>
                    <p className="text-xs text-muted-foreground">
                        Haz clic para {isExpanded ? 'cerrar' : 'expandir'} opciones
                    </p>
                </div>
                {value && (
                    <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => onChange(null)}
                    >
                        <X className="h-4 w-4" />
                    </Button>
                )}
            </div>

            {/* Expanded selector */}
            {isExpanded && (
                <div className="border rounded-lg p-4 space-y-4 animate-fade-in">
                    {/* Tabs */}
                    <div className="flex gap-1 p-1 bg-muted rounded-lg">
                        {[
                            { id: 'stock', label: 'Stock', icon: Camera },
                            { id: 'gradient', label: 'Gradiente', icon: Palette },
                            { id: 'upload', label: 'Subir', icon: Upload },
                        ].map(({ id, label, icon: Icon }) => (
                            <button
                                key={id}
                                type="button"
                                onClick={() => setActiveTab(id as typeof activeTab)}
                                className={cn(
                                    'flex-1 flex items-center justify-center gap-1.5 py-2 px-3 rounded-md text-sm font-medium transition-all',
                                    activeTab === id
                                        ? 'bg-background text-foreground shadow-sm'
                                        : 'text-muted-foreground hover:text-foreground'
                                )}
                            >
                                <Icon className="h-4 w-4" />
                                {label}
                            </button>
                        ))}
                    </div>

                    {/* Stock images */}
                    {activeTab === 'stock' && (
                        <div className="grid grid-cols-3 gap-2">
                            {STOCK_IMAGES.map((img) => {
                                const isSelected = value === img.url
                                const Icon = img.icon
                                return (
                                    <button
                                        key={img.id}
                                        type="button"
                                        onClick={() => onChange(img.url)}
                                        className={cn(
                                            'relative aspect-square rounded-lg overflow-hidden border-2 transition-all hover:scale-[1.02]',
                                            isSelected
                                                ? 'border-primary ring-2 ring-primary/20'
                                                : 'border-transparent hover:border-primary/50'
                                        )}
                                    >
                                        <img
                                            src={img.url}
                                            alt={img.label}
                                            className="h-full w-full object-cover"
                                            loading="lazy"
                                        />
                                        <div className="absolute inset-0 bg-black/40 flex flex-col items-center justify-center opacity-0 hover:opacity-100 transition-opacity">
                                            <Icon className="h-5 w-5 text-white mb-1" />
                                            <span className="text-white text-xs font-medium">{img.label}</span>
                                        </div>
                                        {isSelected && (
                                            <div className="absolute top-1 right-1 bg-primary text-primary-foreground rounded-full p-0.5">
                                                <Check className="h-3 w-3" />
                                            </div>
                                        )}
                                    </button>
                                )
                            })}
                        </div>
                    )}

                    {/* Gradients */}
                    {activeTab === 'gradient' && (
                        <div className="grid grid-cols-3 gap-2">
                            {GRADIENT_BACKGROUNDS.map((grad) => {
                                const isSelected = value === grad.gradient
                                return (
                                    <button
                                        key={grad.id}
                                        type="button"
                                        onClick={() => onChange(grad.gradient)}
                                        className={cn(
                                            'relative aspect-square rounded-lg border-2 transition-all hover:scale-[1.02] flex items-center justify-center',
                                            isSelected
                                                ? 'border-primary ring-2 ring-primary/20'
                                                : 'border-transparent hover:border-primary/50'
                                        )}
                                        style={{ background: grad.gradient }}
                                    >
                                        <span className="text-white text-xs font-medium drop-shadow-md">
                                            {grad.label}
                                        </span>
                                        {isSelected && (
                                            <div className="absolute top-1 right-1 bg-white text-primary rounded-full p-0.5">
                                                <Check className="h-3 w-3" />
                                            </div>
                                        )}
                                    </button>
                                )
                            })}
                        </div>
                    )}

                    {/* Upload */}
                    {activeTab === 'upload' && (
                        <div className="space-y-3">
                            <input
                                ref={fileInputRef}
                                type="file"
                                accept="image/*"
                                onChange={handleFileUpload}
                                className="hidden"
                            />
                            <button
                                type="button"
                                onClick={() => fileInputRef.current?.click()}
                                className="w-full h-32 border-2 border-dashed border-border rounded-lg flex flex-col items-center justify-center gap-2 hover:border-primary/50 hover:bg-muted/50 transition-all"
                            >
                                <Upload className="h-8 w-8 text-muted-foreground" />
                                <span className="text-sm text-muted-foreground">
                                    Haz clic o arrastra una imagen
                                </span>
                                <span className="text-xs text-muted-foreground">
                                    PNG, JPG hasta 5MB
                                </span>
                            </button>
                        </div>
                    )}
                </div>
            )}
        </div>
    )
}
