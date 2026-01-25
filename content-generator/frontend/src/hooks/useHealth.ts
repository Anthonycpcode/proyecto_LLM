import { useQuery } from '@tanstack/react-query'
import { checkHealth } from '@/api/health'

export function useHealth() {
    return useQuery({
        queryKey: ['health'],
        queryFn: checkHealth,
        refetchInterval: 30000, // Refetch cada 30 segundos
        retry: 1,
    })
}
