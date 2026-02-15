import Link from 'next/link'

export default function Home() {
    return (
        <main className="flex min-h-screen flex-col items-center justify-center p-24 bg-gradient-to-br from-slate-900 to-slate-800 text-white">
            <div className="z-10 max-w-5xl w-full items-center justify-center font-mono text-sm flex flex-col gap-8">
                <h1 className="text-4xl font-bold text-center bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-600">
                    Video Survey Platform
                </h1>
                <p className="text-center text-lg text-slate-300 max-w-2xl">
                    Participate in our survey. Your video response helps us understand better.
                    We ensure privacy and security.
                </p>

                <div className="flex gap-4">
                    {/* Hardcoded survey ID for demo purposes, in real app this would be dynamic or admin dashboard */}
                    <Link
                        href="/survey/demo-survey"
                        className="px-6 py-3 rounded-full bg-blue-600 hover:bg-blue-700 transition-all font-semibold shadow-lg hover:shadow-blue-500/20"
                    >
                        Start Demo Survey
                    </Link>
                </div>
            </div>
        </main>
    )
}
