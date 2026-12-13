import { zodResolver } from '@hookform/resolvers/zod'
import { Plus, Trash2 } from 'lucide-react'
import { type ReactNode, useState } from 'react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'

import { useEquipamentos, useGeracoes } from '@/features/catalogo/hooks/useCatalogo'
import { ApiError } from '@/infra/api/client'
import { Button } from '@/shadcn/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/shadcn/ui/dialog'
import { Input } from '@/shadcn/ui/input'
import { Label } from '@/shadcn/ui/label'
import { Select } from '@/shadcn/ui/select'
import { PORTES } from '@/shared/domain'

import { useCreateFazenda } from '../hooks/useFazendas'
import { fazendaCreateSchema, type FazendaCreateInput, type OverrideInput } from '../types/fazenda'

type OverrideRow = { equipamento_id: string; qtd: string; potencia_kw: string }

const AREAS_FORM = [
  { name: 'tem_escritorio', label: 'Escritório' },
  { name: 'tem_cozinha', label: 'Cozinha' },
  { name: 'tem_quarto', label: 'Quarto' },
  { name: 'tem_irrigacao', label: 'Irrigação' },
] as const

export function CriarFazendaDialog() {
  const [open, setOpen] = useState(false)
  const [overrides, setOverrides] = useState<OverrideRow[]>([])
  const geracoes = useGeracoes()
  const equipamentos = useEquipamentos()
  const criar = useCreateFazenda()

  const form = useForm<FazendaCreateInput>({
    resolver: zodResolver(fazendaCreateSchema),
    defaultValues: {
      nome: '',
      tamanho_ha: 80,
      tipo: 'Pequena',
      tem_escritorio: true,
      tem_cozinha: true,
      tem_quarto: true,
      tem_irrigacao: true,
      id_solar: '',
      id_eolica: '',
      id_bateria: 'BAT-001',
      tarifa: 'AZUL_HOROSSAZONAL',
      seed: 20250101,
      ano: 2025,
    },
  })
  const { register, handleSubmit, formState, reset } = form

  const solares = geracoes.data?.filter((g) => g.tipo === 'solar_fv') ?? []
  const eolicas = geracoes.data?.filter((g) => g.tipo === 'eolica') ?? []

  function onSubmit(values: FazendaCreateInput) {
    const limpos: OverrideInput[] = overrides
      .filter((o) => o.equipamento_id)
      .map((o) => ({
        equipamento_id: o.equipamento_id,
        ...(o.qtd.trim() !== '' ? { qtd: Number(o.qtd) } : {}),
        ...(o.potencia_kw.trim() !== '' ? { potencia_kw: Number(o.potencia_kw) } : {}),
      }))
    criar.mutate(
      { input: values, overrides: limpos },
      {
        onSuccess: (f) => {
          toast.success(`Fazenda ${f.id} criada`)
          setOpen(false)
          reset()
          setOverrides([])
        },
        onError: (err) => {
          const msg = err instanceof ApiError ? err.message : 'Falha ao criar fazenda'
          toast.error(msg)
        },
      },
    )
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>
          <Plus className="size-4" /> Nova fazenda
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Nova fazenda</DialogTitle>
          <DialogDescription>
            Campos omitidos nos overrides usam o padrão do catálogo pelo porte.
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-sizes-base">
          <div className="grid grid-cols-2 gap-sizes-base">
            <Field label="Nome" error={formState.errors.nome?.message}>
              <Input placeholder="Fazenda Ribas" {...register('nome')} />
            </Field>
            <Field label="Tamanho (ha)" error={formState.errors.tamanho_ha?.message}>
              <Input type="number" step="any" {...register('tamanho_ha', { valueAsNumber: true })} />
            </Field>
            <Field label="Porte">
              <Select {...register('tipo')}>
                {PORTES.map((p) => (
                  <option key={p} value={p}>
                    {p}
                  </option>
                ))}
              </Select>
            </Field>
          </div>

          <fieldset className="flex flex-wrap gap-sizes-base">
            <legend className="mb-sizes-micro text-span-lg font-medium text-surface-on-surface">
              Áreas ativas
            </legend>
            {AREAS_FORM.map((a) => (
              <label key={a.name} className="flex items-center gap-sizes-micro text-span-lg text-surface-on-surface">
                <input type="checkbox" className="size-4 accent-[var(--primary-primary)]" {...register(a.name)} />
                {a.label}
              </label>
            ))}
          </fieldset>

          <div className="grid grid-cols-3 gap-sizes-base">
            <Field label="Solar">
              <Select {...register('id_solar')}>
                <option value="">(nenhum)</option>
                {solares.map((g) => (
                  <option key={g.id} value={g.id}>
                    {g.id} — {g.pot_nominal_kwp} kWp
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Eólica">
              <Select {...register('id_eolica')}>
                <option value="">(nenhum)</option>
                {eolicas.map((g) => (
                  <option key={g.id} value={g.id}>
                    {g.id} — {g.pot_nominal_kwp} kWp
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Bateria">
              <Input {...register('id_bateria')} />
            </Field>
            <Field label="Tarifa">
              <Input disabled {...register('tarifa')} />
            </Field>
            <Field label="Seed">
              <Input type="number" {...register('seed', { valueAsNumber: true })} />
            </Field>
            <Field label="Ano">
              <Input type="number" {...register('ano', { valueAsNumber: true })} />
            </Field>
          </div>

          <OverridesEditor
            rows={overrides}
            setRows={setOverrides}
            equipamentos={equipamentos.data ?? []}
          />

          <div className="flex justify-end gap-sizes-micro">
            <Button type="button" variant="ghost" onClick={() => setOpen(false)}>
              Cancelar
            </Button>
            <Button type="submit" disabled={criar.isPending}>
              {criar.isPending ? 'Criando…' : 'Criar'}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  )
}

function Field({
  label,
  error,
  children,
}: {
  label: string
  error?: string
  children: ReactNode
}) {
  return (
    <div className="flex flex-col gap-sizes-nano">
      <Label>{label}</Label>
      {children}
      {error ? <span className="text-span-micro text-error-error">{error}</span> : null}
    </div>
  )
}

function OverridesEditor({
  rows,
  setRows,
  equipamentos,
}: {
  rows: OverrideRow[]
  setRows: (r: OverrideRow[]) => void
  equipamentos: { id: string; equipamento: string }[]
}) {
  return (
    <div className="flex flex-col gap-sizes-micro rounded-radius-md border border-ui-outline/50 p-sizes-base">
      <div className="flex items-center justify-between">
        <span className="text-span-lg font-medium text-surface-on-surface">Overrides (opcional)</span>
        <Button
          type="button"
          variant="ghost"
          size="sm"
          onClick={() => setRows([...rows, { equipamento_id: '', qtd: '', potencia_kw: '' }])}
        >
          <Plus className="size-4" /> Adicionar
        </Button>
      </div>
      {rows.map((row, i) => (
        <div key={i} className="grid grid-cols-[1fr_5rem_6rem_auto] items-center gap-sizes-micro">
          <Select
            value={row.equipamento_id}
            onChange={(e) => setRows(rows.map((r, j) => (j === i ? { ...r, equipamento_id: e.target.value } : r)))}
          >
            <option value="">equipamento…</option>
            {equipamentos.map((e) => (
              <option key={e.id} value={e.id}>
                {e.equipamento} ({e.id})
              </option>
            ))}
          </Select>
          <Input
            placeholder="qtd"
            type="number"
            step="any"
            value={row.qtd}
            onChange={(e) => setRows(rows.map((r, j) => (j === i ? { ...r, qtd: e.target.value } : r)))}
          />
          <Input
            placeholder="kW"
            type="number"
            step="any"
            value={row.potencia_kw}
            onChange={(e) => setRows(rows.map((r, j) => (j === i ? { ...r, potencia_kw: e.target.value } : r)))}
          />
          <Button
            type="button"
            variant="ghost"
            size="icon"
            aria-label="Remover"
            onClick={() => setRows(rows.filter((_, j) => j !== i))}
          >
            <Trash2 className="size-4 text-error-error" />
          </Button>
        </div>
      ))}
    </div>
  )
}
