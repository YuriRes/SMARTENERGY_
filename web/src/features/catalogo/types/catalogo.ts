// Tipos do catálogo do FEMS, vindos do esquema da nossa API (operação catalogo_fems).
// O catálogo é só leitura no dashboard: mudá-lo mudaria os dados de referência.
import type { Modelo } from '@/infra/api/operacao'
import type { Area, TipoGeracao, TipoHorario } from '@/shared/domain'

export type Equipamento = Omit<Modelo<'EquipamentoFEMS'>, 'area'> & { area: Area }
export type Geracao = Omit<Modelo<'GeradorFEMS'>, 'tipo'> & { tipo: TipoGeracao }
export type TarifaHora = Omit<Modelo<'TarifaHoraFEMS'>, 'tipo'> & { tipo: TipoHorario }
export interface Catalogo {
  equipamentos: Equipamento[]
  geracoes: Geracao[]
  tarifa_nome: string
  tarifa: TarifaHora[]
}
