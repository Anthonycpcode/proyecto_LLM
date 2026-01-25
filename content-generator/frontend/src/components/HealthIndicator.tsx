import { useHealth } from '@/hooks/useHealth'
import { Badge } from '@/components/ui/badge'
import { Activity } from 'lucide-react'

export function HealthIndicator() {
    const { data, isLoading, isError } = useHealth()

    if (isLoading) {
        return (
            <Badge variant="secondary" className="gap-1">
                <Activity className="h-3 w-3 animate-pulse" />
                <span>Conectando...</span>
            </Badge>
        )
    }

    if (isError || !data) {
        return (
            <Badge variant="destructive" className="gap-1">
                <Activity className="h-3 w-3" />
                <span>Desconectado</span>
            </Badge>
        )
    }

    const statusConfig = {
        healthy: { variant: 'success' as const, label: 'Online' },
        degraded: { variant: 'warning' as const, label: 'Degradado' },
        unhealthy: { variant: 'destructive' as const, label: 'Offline' },
    }

    const config = statusConfig[data.status]

    return (
        <Badge variant={config.variant} className="gap-1">
            <Activity className="h-3 w-3" />
            <span>{config.label}</span>
        </Badge>
    )
}
