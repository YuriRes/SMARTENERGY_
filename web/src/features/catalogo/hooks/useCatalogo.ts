import { useQuery } from '@tanstack/react-query'

import * as catalogoApi from '../api/catalogoApi'

// Uma consulta só (o catálogo é pequeno e estático); os hooks recortam a parte que cada tela usa.
function useCatalogo() {
  return useQuery({ queryKey: ['catalogo-fems'], queryFn: catalogoApi.getCatalogo, staleTime: Infinity })
}

export function useEquipamentos() {
  const q = useCatalogo()
  return { ...q, data: q.data?.equipamentos }
}
export function useGeracoes() {
  const q = useCatalogo()
  return { ...q, data: q.data?.geracoes }
}
export function useTarifa() {
  const q = useCatalogo()
  return { ...q, data: q.data ? { nome: q.data.tarifa_nome, horas: q.data.tarifa } : undefined }
}
