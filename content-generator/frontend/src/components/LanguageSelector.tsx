import { LANGUAGES, type Language } from '@/api/types'
import { cn } from '@/lib/utils'
import { Check } from 'lucide-react'

interface LanguageSelectorProps {
    value: Language[]
    onChange: (languages: Language[]) => void
}

export function LanguageSelector({ value, onChange }: LanguageSelectorProps) {
    const toggleLanguage = (lang: Language) => {
        if (value.includes(lang)) {
            // No permitir quitar todos los idiomas
            if (value.length > 1) {
                onChange(value.filter((l) => l !== lang))
            }
        } else {
            onChange([...value, lang])
        }
    }

    const selectAll = () => {
        onChange(LANGUAGES.map(l => l.value))
    }

    const selectNone = () => {
        // Mantener al menos español
        onChange(['es'])
    }

    return (
        <div className="space-y-3">
            <div className="flex flex-wrap gap-2">
                {LANGUAGES.map((lang) => {
                    const isSelected = value.includes(lang.value)
                    return (
                        <button
                            key={lang.value}
                            type="button"
                            onClick={() => toggleLanguage(lang.value)}
                            className={cn(
                                'relative flex items-center gap-2 px-3 py-2 rounded-full border-2 text-sm transition-all duration-200',
                                'hover:scale-[1.02] active:scale-[0.98]',
                                isSelected
                                    ? 'border-primary bg-primary/10 text-primary shadow-sm shadow-primary/20'
                                    : 'border-border bg-background text-muted-foreground hover:border-primary/50 hover:bg-muted/50'
                            )}
                        >
                            {isSelected && (
                                <span className="absolute -top-1 -right-1 bg-primary text-primary-foreground rounded-full p-0.5">
                                    <Check className="h-2.5 w-2.5" />
                                </span>
                            )}
                            <span className="text-base">{lang.flag}</span>
                            <span className="font-medium">{lang.label}</span>
                        </button>
                    )
                })}
            </div>

            {/* Quick actions */}
            <div className="flex items-center gap-3 text-xs">
                <span className="text-muted-foreground">
                    {value.length} de {LANGUAGES.length} seleccionados
                </span>
                <button
                    type="button"
                    onClick={selectAll}
                    className="text-primary hover:underline"
                >
                    Todos
                </button>
                <button
                    type="button"
                    onClick={selectNone}
                    className="text-primary hover:underline"
                >
                    Solo español
                </button>
            </div>
        </div>
    )
}
