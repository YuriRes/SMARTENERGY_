import { zodResolver } from '@hookform/resolvers/zod'
import { Plus, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'

import { ApiError } from '@/infra/api/client'
import { Button } from '@/shadcn/ui/button'
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/shadcn/ui/dialog'
import { Input } from '@/shadcn/ui/input'
import { Label } from '@/shadcn/ui/label'
import { Select } from '@/shadcn/ui/select'
import { Spinner } from '@/shadcn/ui/spinner'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'
import { AREAS, AREA_LABEL } from '@/shared/domain'

import { useCreateEquipamento, useDeleteEquipamento, useEquipamentos } from '../hooks/useCatalogo'
import { equipamentoCreateSchema, type EquipamentoCreateInput } from '../types/catalogo'

export function EquipamentosTab() {
  const { data, isLoading } = useEquipamentos()
  const del = useDeleteEquipamento()

  function handleDelete(id: string) {
    if (!window.confirm(`Excluir o equipamento ${id}?`)) return
    del.mutate(id, {
      onSuccess: () => toast.success('Equipamento excluído'),
      onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao excluir'),
    })
  }

  return (
    <div className="flex flex-col gap-sizes-base">
      <div className="flex justify-end">
        <NovoEquipamentoDialog />
      </div>
      {isLoading ? (
        <Spinner />
      ) : (
        <Table>
          <THead>
            <TR>
              <TH>ID</TH>
              <TH>Área</TH>
              <TH>Equipamento</TH>
              <TH className="text-right">Potência (kW)</TH>
              <TH className="text-right">Peq/Méd/Grd</TH>
              <TH className="text-right">Ações</TH>
            </TR>
          </THead>
          <TBody>
            {(data ?? []).map((e) => (
              <TR key={e.id}>
                <TD className="font-medium">{e.id}</TD>
                <TD>{AREA_LABEL[e.area]}</TD>
                <TD>{e.equipamento}</TD>
                <TD className="text-right tabular-nums">{e.potencia_kw}</TD>
                <TD className="text-right tabular-nums">
                  {e.qtd_peq}/{e.qtd_med}/{e.qtd_grande}
                </TD>
                <TD>
                  <div className="flex justify-end">
                    <Button variant="ghost" size="icon" aria-label={`Excluir ${e.id}`} onClick={() => handleDelete(e.id)}>
                      <Trash2 className="size-4 text-error-error" />
                    </Button>
                  </div>
                </TD>
              </TR>
            ))}
          </TBody>
        </Table>
      )}
    </div>
  )
}

const PERFIL_LIGADO = Array.from({ length: 24 }, () => 1)
const PERFIL_DESLIGADO = Array.from({ length: 24 }, () => 0)

function NovoEquipamentoDialog() {
  const [open, setOpen] = useState(false)
  const criar = useCreateEquipamento()
  const { register, handleSubmit, reset, watch, setValue } = useForm<EquipamentoCreateInput>({
    resolver: zodResolver(equipamentoCreateSchema),
    defaultValues: {
      area: 'escritorio',
      equipamento: '',
      potencia_kw: 0.1,
      qtd_peq: 1,
      qtd_med: 1,
      qtd_grande: 1,
      perfil_horario: PERFIL_LIGADO,
    },
  })
  const perfil = watch('perfil_horario')

  function toggleHora(h: number) {
    setValue(
      'perfil_horario',
      perfil.map((v, i) => (i === h ? (v ? 0 : 1) : v)),
      { shouldValidate: true },
    )
  }

  function onSubmit(values: EquipamentoCreateInput) {
    criar.mutate(values, {
      onSuccess: (equip) => {
        toast.success(`Equipamento ${equip.id} criado`)
        setOpen(false)
        reset()
      },
      onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao criar'),
    })
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>
          <Plus className="size-4" /> Novo equipamento
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Novo equipamento</DialogTitle>
        </DialogHeader>
        <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-2 gap-sizes-base">
          <div className="flex flex-col gap-sizes-nano">
            <Label>Área</Label>
            <Select {...register('area')}>
              {AREAS.map((a) => (
                <option key={a} value={a}>
                  {AREA_LABEL[a]}
                </option>
              ))}
            </Select>
          </div>
          <div className="col-span-2 flex flex-col gap-sizes-nano">
            <Label>Equipamento</Label>
            <Input placeholder="Nome do equipamento" {...register('equipamento')} />
          </div>
          <div className="flex flex-col gap-sizes-nano">
            <Label>Potência (kW)</Label>
            <Input type="number" step="any" {...register('potencia_kw', { valueAsNumber: true })} />
          </div>
          <div className="flex flex-col gap-sizes-nano">
            <Label>Qtd Pequena</Label>
            <Input type="number" step="any" {...register('qtd_peq', { valueAsNumber: true })} />
          </div>
          <div className="flex flex-col gap-sizes-nano">
            <Label>Qtd Média</Label>
            <Input type="number" step="any" {...register('qtd_med', { valueAsNumber: true })} />
          </div>
          <div className="flex flex-col gap-sizes-nano">
            <Label>Qtd Grande</Label>
            <Input type="number" step="any" {...register('qtd_grande', { valueAsNumber: true })} />
          </div>
          <div className="col-span-2 flex flex-col gap-sizes-micro">
            <div className="flex items-center justify-between">
              <Label>Perfil horário (horas ligadas)</Label>
              <div className="flex gap-sizes-micro">
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={() => setValue('perfil_horario', PERFIL_LIGADO, { shouldValidate: true })}
                >
                  Marcar todas
                </Button>
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={() => setValue('perfil_horario', PERFIL_DESLIGADO, { shouldValidate: true })}
                >
                  Limpar
                </Button>
              </div>
            </div>
            <div className="grid grid-cols-6 gap-sizes-nano">
              {perfil.map((v, h) => (
                <label
                  key={h}
                  className="flex items-center gap-sizes-nano text-span-micro text-surface-on-surface"
                >
                  <input
                    type="checkbox"
                    className="size-4 accent-[var(--primary-primary)]"
                    checked={v === 1}
                    onChange={() => toggleHora(h)}
                  />
                  {String(h).padStart(2, '0')}h
                </label>
              ))}
            </div>
          </div>
          <div className="col-span-2 flex justify-end gap-sizes-micro">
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
