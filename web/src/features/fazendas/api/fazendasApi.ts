// Fazendas do FEMS pela nossa camada de serviço (configs/fazendas/, sem Postgres).
import { chamar } from '@/infra/api/operacao'

import type {
  FaturaHora,
  Fazenda,
  FazendaCreateInput,
  OverrideInput,
  Ranking,
  ResumoMes,
} from '../types/fazenda'

export async function listFazendas(): Promise<Fazenda[]> {
  return (await chamar('listar_fazendas')).fazendas as Fazenda[]
}

export async function getFazenda(id: string): Promise<Fazenda> {
  return (await chamar('ler_fazenda', { id })) as Fazenda
}

export async function createFazenda(input: FazendaCreateInput, overrides: OverrideInput[]): Promise<Fazenda> {
  const { tarifa: _tarifa, ...resto } = input
  return (await chamar('criar_fazenda', {
    ...resto,
    id_solar: input.id_solar || null,
    id_eolica: input.id_eolica || null,
    id_bateria: input.id_bateria || null,
    overrides,
  })) as Fazenda
}

export async function deleteFazenda(id: string): Promise<void> {
  await chamar('apagar_fazenda', { id })
}

export async function getSimulacao(id: string): Promise<{ resumo: ResumoMes[]; ranking: Ranking }> {
  const r = await chamar('simular_fazenda', { id })
  return { resumo: r.resumo, ranking: { por_area: r.ranking as Ranking['por_area'] } }
}

export async function getSerie(id: string, mes: number): Promise<FaturaHora[]> {
  return (await chamar('serie_fazenda', { id, mes })).horas as FaturaHora[]
}

export function gerarDataset(id: string) {
  return chamar('gerar_dataset', { id })
}
