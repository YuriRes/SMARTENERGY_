import { Link, useParams } from '@tanstack/react-router'
import { ArrowLeft, Download, LineChart } from 'lucide-react'
import { type ReactNode, useState } from 'react'
import { toast } from 'sonner'

import { ApiError, downloadBlob } from '@/infra/api/client'
import { Badge } from '@/shadcn/ui/badge'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Spinner } from '@/shadcn/ui/spinner'
import { formatBRL, formatKwh } from '@/shared/domain'

import { CargasTable } from '../components/CargasTable'
import { ConsumoGeracaoChart } from '../components/ConsumoGeracaoChart'
import { CustoMensalChart } from '../components/CustoMensalChart'
import { RankingPorArea } from '../components/RankingPorArea'
import { useFazenda, useRanking, useResumo } from '../hooks/useFazendas'

const PORTE_VARIANT = { Pequena: 'success', Média: 'primary', Grande: 'premium' } as const

export function FazendaDashboardPage() {
  const { id } = useParams({ from: '/fazendas/$id' })
  const fazenda = useFazenda(id)
  const resumo = useResumo(id)
  const ranking = useRanking(id)
  const [baixando, setBaixando] = useState(false)

  async function baixarDataset() {
    setBaixando(true)
    try {
      await downloadBlob(`/v1/fazendas/${id}/dataset`, `${id}_consumo_fatura.parquet`)
    } catch (e) {
      toast.error(e instanceof ApiError ? e.message : 'Falha ao baixar dataset')
    } finally {
      setBaixando(false)
    }
  }

  const totais = resumo.data?.reduce(
    (acc, m) => ({
      consumo: acc.consumo + m.consumo_kwh,
      geracao: acc.geracao + m.geracao_kwh,
      custo: acc.custo + m.custo_total_rs,
    }),
    { consumo: 0, geracao: 0, custo: 0 },
  )
  const autossuf = totais && totais.consumo > 0 ? (totais.geracao / totais.consumo) * 100 : 0

  return (
    <div className="flex flex-col gap-sizes-large">
      <div className="flex flex-wrap items-center justify-between gap-sizes-base">
        <div className="flex items-center gap-sizes-base">
          <Link to="/">
            <Button variant="ghost" size="icon" aria-label="Voltar">
              <ArrowLeft className="size-5" />
            </Button>
          </Link>
          <div>
            <div className="flex items-center gap-sizes-micro">
              <h2 className="text-h3 font-medium text-surface-on-surface">
                {fazenda.data?.nome ?? id}
              </h2>
              {fazenda.data ? (
                <Badge variant={PORTE_VARIANT[fazenda.data.tipo]}>{fazenda.data.tipo}</Badge>
              ) : null}
            </div>
            <p className="text-span text-surface-on-surface-variant">{id}</p>
          </div>
        </div>
        <div className="flex items-center gap-sizes-micro">
          <Button variant="outline" onClick={baixarDataset} disabled={baixando}>
            <Download className="size-4" /> {baixando ? 'Baixando…' : 'Baixar dataset'}
          </Button>
          <Link to="/fazendas/$id/serie" params={{ id }}>
            <Button variant="outline">
              <LineChart className="size-4" /> Série horária
            </Button>
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-sizes-base sm:grid-cols-2 lg:grid-cols-4">
        <StatCard titulo="Consumo/ano" valor={totais ? `${formatKwh(totais.consumo)} kWh` : '—'} />
        <StatCard titulo="Geração/ano" valor={totais ? `${formatKwh(totais.geracao)} kWh` : '—'} />
        <StatCard titulo="Custo/ano" valor={totais ? formatBRL(totais.custo) : '—'} />
        <StatCard titulo="Autossuficiência" valor={totais ? `${autossuf.toFixed(0)}%` : '—'} />
      </div>

      <div className="grid grid-cols-1 gap-sizes-base xl:grid-cols-2">
        <ChartCard titulo="Custo mensal (Ponta × Fora-Ponta)">
          {resumo.isLoading ? <Loading /> : resumo.data ? <CustoMensalChart data={resumo.data} /> : <Erro />}
        </ChartCard>
        <ChartCard titulo="Consumo × Geração mensal">
          {resumo.isLoading ? <Loading /> : resumo.data ? <ConsumoGeracaoChart data={resumo.data} /> : <Erro />}
        </ChartCard>
      </div>

      <section className="flex flex-col gap-sizes-micro">
        <h3 className="text-h5 font-medium text-surface-on-surface">Cargas instanciadas</h3>
        {fazenda.isLoading ? <Loading /> : fazenda.data ? <CargasTable cargas={fazenda.data.cargas} /> : <Erro />}
      </section>

      <section className="flex flex-col gap-sizes-micro">
        <h3 className="text-h5 font-medium text-surface-on-surface">
          Equipamentos que mais gastam, por área
        </h3>
        {ranking.isLoading ? <Loading /> : ranking.data ? <RankingPorArea ranking={ranking.data} /> : <Erro />}
      </section>
    </div>
  )
}

function StatCard({ titulo, valor }: { titulo: string; valor: string }) {
  return (
    <Card>
      <CardContent className="flex flex-col gap-sizes-nano p-sizes-base pt-sizes-base">
        <span className="text-span text-surface-on-surface-variant">{titulo}</span>
        <span className="text-h4 font-medium text-surface-on-surface tabular-nums">{valor}</span>
      </CardContent>
    </Card>
  )
}

function ChartCard({ titulo, children }: { titulo: string; children: ReactNode }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{titulo}</CardTitle>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  )
}

function Loading() {
  return (
    <div className="flex h-[300px] items-center justify-center">
      <Spinner />
    </div>
  )
}

function Erro() {
  return <p className="text-span text-error-error">Falha ao carregar (backend no ar?).</p>
}
