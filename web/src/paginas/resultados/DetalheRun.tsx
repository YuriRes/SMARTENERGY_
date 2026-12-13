import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shadcn/ui/tabs'

import { ExplorarDia } from './ExplorarDia'
import { ExportarArquivar } from './ExportarArquivar'
import { Maquinas } from './Maquinas'
import { ResumoDoRun } from './ResumoDoRun'

/** Detalhe de um run em abas (fase 10.1 do plano). */
export function DetalheRun({ runId }: { runId: string }) {
  return (
    <Tabs defaultValue="resumo">
      <TabsList>
        <TabsTrigger value="resumo">Resumo</TabsTrigger>
        <TabsTrigger value="dia">Explorar dia</TabsTrigger>
        <TabsTrigger value="maquinas">Máquinas</TabsTrigger>
        <TabsTrigger value="exportar">Exportar e arquivar</TabsTrigger>
      </TabsList>
      <TabsContent value="resumo">
        <ResumoDoRun runId={runId} />
      </TabsContent>
      <TabsContent value="dia">
        <ExplorarDia runId={runId} />
      </TabsContent>
      <TabsContent value="maquinas">
        <Maquinas runId={runId} />
      </TabsContent>
      <TabsContent value="exportar">
        <ExportarArquivar runId={runId} />
      </TabsContent>
    </Tabs>
  )
}
