import { HealthIndicator } from './HealthIndicator'
import { ThemeToggle } from './ThemeToggle'
import { Sparkles, Github } from 'lucide-react'

export function Header() {
    return (
        <header className="border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 sticky top-0 z-50">
            <div className="container mx-auto px-4">
                <div className="flex h-16 items-center justify-between">
                    <div className="flex items-center gap-3">
                        <div className="flex items-center justify-center h-10 w-10 rounded-lg bg-gradient-to-br from-primary/20 to-primary/5 border border-primary/20">
                            <Sparkles className="h-6 w-6 text-primary" />
                        </div>
                        <div>
                            <h1 className="text-xl font-bold bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text">
                                Content Generator
                            </h1>
                            <p className="text-xs text-muted-foreground">
                                Multi-language AI Content
                            </p>
                        </div>
                    </div>

                    <div className="flex items-center gap-2">
                        <HealthIndicator />
                        <ThemeToggle />
                        <a
                            href="https://github.com"
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-muted-foreground hover:text-foreground transition-colors p-2"
                        >
                            <Github className="h-5 w-5" />
                        </a>
                    </div>
                </div>
            </div>
        </header>
    )
}
