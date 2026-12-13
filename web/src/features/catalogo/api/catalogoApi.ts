import { chamar } from '@/infra/api/operacao'

import type { Catalogo } from '../types/catalogo'

export function getCatalogo(): Promise<Catalogo> {
  return chamar('catalogo_fems') as Promise<Catalogo>
}
