import { Link, useParams } from '@tanstack/react-router'
import { ArrowLeft, Database, FlaskConical, LineChart } from 'lucide-react'
import { type ReactNode } from 'react'
import { toast } from 'sonner'

import { ApiError } from '@/infra/api/client'
import { Badge } from '@/shadcn/ui/badge'
import { Button } from '@/shadcn/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/shadcn/ui/card'
import { Spinner } from '@/shadcn/ui/spinner'
import { formatBRL, formatKwh } from '@/shared/domain'

import { CargasTable } from '../components/CargasTable'
import { ConsumoGeracaoChart } from '../components/ConsumoGeracaoChart'
import { CustoMensalChart } from '../components/CustoMensalChart'
import { RankingPorArea } from '../components/RankingPorArea'
import { useFazenda, useGerarDataset, useSimulacao } from '../hooks/useFazendas'

const PORTE_VARIANT = { Pequena: 'success', Média: 'primary', Grande: 'premium' } as const

export function FazendaDashboardPage() {
  const { id } = useParams({ from: '/fazendas/$id' })
  const fazenda = useFazenda(id)
  const sim = useSimulacao(id)
  const resumo = { ...sim, data: sim.data?.resumo }
  const ranking = { ...sim, data: sim.data?.ranking }
  const dataset = useGerarDataset()

  function gerarDataset() {
    dataset.mutate(id, {
      onSuccess: (d) => toast.success(`Dataset (${d.dias} dias) em ${d.caminho}. Use a fonte fems-parquet com esse caminho.`),
      onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao gerar dataset'),
    })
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
          <Link to="/fazendas">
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
          <Link to="/experimentos" search={{ fonte: 'fems', fazenda: id }}>
            <Button>
              <FlaskConical className="size-4" /> Treinar nesta fazenda
            </Button>
          </Link>
          <Button variant="outline" onClick={gerarDataset} disabled={dataset.isPending}>
            <Database className="size-4" /> {dataset.isPending ? 'Gerando…' : 'Gerar dataset'}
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
  return <p className="text-span text-error-error">Falha ao carregar (servidor no ar?).</p>
}
