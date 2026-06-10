<x-filament-panels::page>
    <div class="space-y-6">
        <div class="bg-white dark:bg-gray-800 rounded-xl p-6 shadow">
            <h2 class="text-lg font-semibold mb-4">Codis QR per a l'exposició: {{ $record->traduccio('ca')?->titol ?? $record->slug }}</h2>

            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                @foreach(['ca' => 'Català', 'es' => 'Castellà', 'en' => 'Anglès', 'fr' => 'Francès'] as $code => $name)
                    <div class="qr-card flex flex-col items-center p-4 border rounded-lg" data-qr-name="qr-{{ $record->slug }}-{{ $code }}">
                        <p class="text-sm font-semibold mb-3">{{ $name }}</p>

                        <div class="bg-white p-2 rounded-lg mb-3">
                            {!! $this->getQrSvgForIdioma($code) !!}
                        </div>

                        <p class="text-xs text-gray-500 mb-3 text-center break-all">
                            {{ $this->getQrUrlForIdioma($code) }}
                        </p>

                        <div class="flex flex-wrap items-center justify-center gap-2">
                            <a
                                href="{{ route('exposicio.qr.download', ['id' => $record->id, 'idioma' => $code]) }}"
                                class="inline-flex items-center gap-1.5 px-3 py-1.5 bg-primary-600 hover:bg-primary-700 text-white text-sm font-medium rounded-lg transition"
                            >
                                <x-heroicon-o-arrow-down-tray class="w-4 h-4" />
                                SVG
                            </a>
                            <button
                                type="button"
                                onclick="qrDownloadPng(this)"
                                class="inline-flex items-center gap-1.5 px-3 py-1.5 bg-primary-600 hover:bg-primary-700 text-white text-sm font-medium rounded-lg transition"
                            >
                                <x-heroicon-o-arrow-down-tray class="w-4 h-4" />
                                <span class="qr-btn-label">PNG</span>
                            </button>
                            <button
                                type="button"
                                onclick="qrCopyImage(this)"
                                class="inline-flex items-center gap-1.5 px-3 py-1.5 bg-gray-600 hover:bg-gray-700 text-white text-sm font-medium rounded-lg transition"
                            >
                                <x-heroicon-o-clipboard-document class="w-4 h-4" />
                                <span class="qr-btn-label">Copiar</span>
                            </button>
                        </div>
                    </div>
                @endforeach
            </div>
        </div>

        <div class="bg-white dark:bg-gray-800 rounded-xl p-6 shadow">
            <h3 class="font-semibold mb-4">Instruccions</h3>
            <ul class="text-sm text-gray-600 dark:text-gray-400 space-y-2">
                <li>• Cada codi QR porta directament a la pàgina de l'exposició en l'idioma corresponent.</li>
                <li>• "SVG" i "PNG" descarreguen el codi QR; "Copiar" el copia al porta-retalls com a imatge.</li>
                <li>• Copiar imatges només funciona en connexions segures (HTTPS) o a localhost.</li>
                <li>• Els codis QR es poden imprimir per col·locar-los a l'entrada de l'exposició.</li>
            </ul>
        </div>
    </div>

    @include('filament.partials.qr-scripts')
</x-filament-panels::page>
