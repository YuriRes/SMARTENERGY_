import { clsx, type ClassValue } from 'clsx'
import { extendTailwindMerge } from 'tailwind-merge'

// Os tamanhos de fonte do design system (text-h1, text-span, …) são classes próprias.
// Sem registrá-los, o tailwind-merge os confunde com cor de texto e apaga a cor
// (ex.: botão size="sm" perdia o text-primary-on-primary). Alteração nossa: ver ORIGEM.md.
const twMerge = extendTailwindMerge({
  extend: {
    theme: {
      text: ['title', 'subtitle', 'h1', 'h2', 'h3', 'h4', 'h5', 'body-p', 'span-lg', 'span', 'span-micro'],
    },
  },
})

export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs))
}
