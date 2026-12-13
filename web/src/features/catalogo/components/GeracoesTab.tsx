import { zodResolver } from '@hookform/resolvers/zod'
import { Plus, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'

import { ApiError } from '@/infra/api/client'
import { Badge } from '@/shadcn/ui/badge'
import { Button } from '@/shadcn/ui/button'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/shadcn/ui/dialog'
import { Input } from '@/shadcn/ui/input'
import { Label } from '@/shadcn/ui/label'
import { Select } from '@/shadcn/ui/select'
import { Spinner } from '@/shadcn/ui/spinner'
import { TBody, TD, TH, THead, TR, Table } from '@/shadcn/ui/table'
import { TIPO_GERACAO, TIPO_GERACAO_LABEL } from '@/shared/domain'

import { useCreateGeracao, useDeleteGeracao, useGeracoes } from '../hooks/useCatalogo'
import { geracaoCreateSchema, type GeracaoCreateInput } from '../types/catalogo'

export function GeracoesTab() {
  const { data, isLoading } = useGeracoes()
  const del = useDeleteGeracao()

  function handleDelete(id: string) {
    if (!window.confirm(`Excluir o gerador ${id}?`)) return
    del.mutate(id, {
      onSuccess: () => toast.success('Gerador excluído'),
      onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao excluir'),
    })
  }

  return (
    <div className="flex flex-col gap-sizes-base">
      <div className="flex justify-end">
        <NovoGeradorDialog />
      </div>
      {isLoading ? (
        <Spinner />
      ) : (
        <Table>
          <THead>
            <TR>
              <TH>ID</TH>
              <TH>Tipo</TH>
              <TH className="text-right">kWp</TH>
              <TH className="text-right">Efic. %</TH>
              <TH className="text-right">Ref.</TH>
              <TH className="text-right">Máx/Mín</TH>
              <TH className="text-right">Ações</TH>
            </TR>
          </THead>
          <TBody>
            {(data ?? []).map((g) => (
              <TR key={g.id}>
                <TD className="font-medium">{g.id}</TD>
                <TD>
                  <Badge variant={g.tipo === 'solar_fv' ? 'warning' : 'primary'}>
                    {TIPO_GERACAO_LABEL[g.tipo]}
                  </Badge>
                </TD>
                <TD className="text-right tabular-nums">{g.pot_nominal_kwp}</TD>
                <TD className="text-right tabular-nums">{g.eficiencia_pct}</TD>
                <TD className="text-right tabular-nums">{g.ref_conversao}</TD>
                <TD className="text-right tabular-nums">
                  {g.gen_max_kw}/{g.gen_min_kw}
                </TD>
                <TD>
                  <div className="flex justify-end">
                    <Button variant="ghost" size="icon" aria-label={`Excluir ${g.id}`} onClick={() => handleDelete(g.id)}>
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

function NovoGeradorDialog() {
  const [open, setOpen] = useState(false)
  const criar = useCreateGeracao()
  const { register, handleSubmit, reset } = useForm<GeracaoCreateInput>({
    resolver: zodResolver(geracaoCreateSchema),
    defaultValues: {
      id: '',
      tipo: 'solar_fv',
      pot_nominal_kwp: 10,
      eficiencia_pct: 85,
      ref_conversao: 1100,
      gen_max_kw: 10,
      gen_min_kw: 0.5,
    },
  })

  function onSubmit(values: GeracaoCreateInput) {
    criar.mutate(values, {
      onSuccess: () => {
        toast.success('Gerador criado')
        setOpen(false)
        reset()
      },
      onError: (e) => toast.error(e instanceof ApiError ? e.message : 'Falha ao criar'),
    })
  }

  const campos = [
    { name: 'pot_nominal_kwp', label: 'Pot. nominal (kWp)' },
    { name: 'eficiencia_pct', label: 'Eficiência (%)' },
    { name: 'ref_conversao', label: 'Ref. conversão' },
    { name: 'gen_max_kw', label: 'Gen. máx (kW)' },
    { name: 'gen_min_kw', label: 'Gen. mín (kW)' },
  ] as const

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>
          <Plus className="size-4" /> Novo gerador
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Novo gerador</DialogTitle>
        </DialogHeader>
        <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-2 gap-sizes-base">
          <div className="flex flex-col gap-sizes-nano">
            <Label>ID</Label>
            <Input placeholder="SOL-XYZ" {...register('id')} />
          </div>
          <div className="flex flex-col gap-sizes-nano">
            <Label>Tipo</Label>
            <Select {...register('tipo')}>
              {TIPO_GERACAO.map((t) => (
                <option key={t} value={t}>
                  {TIPO_GERACAO_LABEL[t]}
                </option>
              ))}
            </Select>
          </div>
          {campos.map((c) => (
            <div key={c.name} className="flex flex-col gap-sizes-nano">
              <Label>{c.label}</Label>
              <Input type="number" step="any" {...register(c.name, { valueAsNumber: true })} />
            </div>
          ))}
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
