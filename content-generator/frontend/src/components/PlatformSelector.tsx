import { cn } from '@/lib/utils'
import { PLATFORMS, type Platform } from '@/api/types'
import { Check } from 'lucide-react'

interface PlatformSelectorProps {
    value: Platform
    onChange: (platform: Platform) => void
}

export function PlatformSelector({ value, onChange }: PlatformSelectorProps) {
    return (
        <div className="flex flex-wrap gap-2">
            {PLATFORMS.map((platform) => {
                const isSelected = value === platform.value
                return (
                    <button
                        key={platform.value}
                        type="button"
                        onClick={() => onChange(platform.value)}
                        className={cn(
                            'relative flex items-center gap-2 px-4 py-2.5 rounded-lg border-2 transition-all duration-200',
                            'hover:scale-[1.02] active:scale-[0.98]',
                            isSelected
                                ? 'border-primary bg-primary/10 text-primary shadow-md shadow-primary/20'
                                : 'border-border bg-background text-muted-foreground hover:border-primary/50 hover:bg-muted/50'
                        )}
                    >
                        {isSelected && (
                            <span className="absolute -top-1.5 -right-1.5 bg-primary text-primary-foreground rounded-full p-0.5">
                                <Check className="h-3 w-3" />
                            </span>
                        )}
                        <span className="text-xl">{platform.icon}</span>
                        <div className="flex flex-col items-start">
                            <span className="font-semibold text-sm">{platform.label}</span>
                            <span className="text-[10px] text-muted-foreground">
                                máx. {platform.maxChars} chars
                            </span>
                        </div>
                    </button>
                )
            })}
        </div>
    )
}
