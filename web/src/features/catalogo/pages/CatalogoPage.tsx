import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/shadcn/ui/tabs'

import { EquipamentosTab } from '../components/EquipamentosTab'
import { GeracoesTab } from '../components/GeracoesTab'
import { TarifasTab } from '../components/TarifasTab'

export function CatalogoPage() {
  return (
    <div className="flex flex-col gap-sizes-large">
      <div>
        <h2 className="text-h3 font-medium text-surface-on-surface">Catálogo</h2>
        <p className="text-span text-surface-on-surface-variant">
          Equipamentos padrão, geração e tarifa do FEMS: a base de toda fazenda. Só leitura aqui, porque mudar o catálogo muda os dados de referência; para variar uma fazenda, use os ajustes (overrides) ao criá-la.
        </p>
      </div>
      <Tabs defaultValue="equipamentos">
        <TabsList>
          <TabsTrigger value="equipamentos">Equipamentos</TabsTrigger>
          <TabsTrigger value="geracao">Geração</TabsTrigger>
          <TabsTrigger value="tarifa">Tarifa</TabsTrigger>
        </TabsList>
        <TabsContent value="equipamentos">
          <EquipamentosTab />
        </TabsContent>
        <TabsContent value="geracao">
          <GeracoesTab />
        </TabsContent>
        <TabsContent value="tarifa">
          <TarifasTab />
        </TabsContent>
      </Tabs>
    </div>
  )
}
