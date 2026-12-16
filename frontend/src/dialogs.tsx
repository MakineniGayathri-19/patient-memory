import { type FormEvent, type ReactNode, useEffect, useRef, useState } from 'react'
import { Check, Copy, Plus, X } from 'lucide-react'
import { ApiError } from './api'
import { capital, isRising, showDate, showUnit, today } from './format'
import type { Alert, HandoverNote, Person, RememberedEvent, Result, TestInfo } from './types'

type Form = Record<string, string>
type Save = (body: unknown) => Promise<void>

// The name is kept for the next form, until the page is closed.
let lastName = ''

function Dialog({ title, children, onClose }: { title: string; children: ReactNode; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => { ref.current!.showModal() }, [])
  return (
    <dialog ref={ref} onClose={onClose} aria-labelledby="dialog-title">
      <header>
        <h2 id="dialog-title">{title}</h2>
        <button type="button" className="icon" aria-label="Close" onClick={onClose}><X size={20} /></button>
      </header>
      {children}
    </dialog>
  )
}

interface FormDialogProps {
  title: string
  action: string
  children: ReactNode
  onClose: () => void
  onSave: (form: Form) => Promise<void>
}

function FormDialog({ title, action, onClose, onSave, children }: FormDialogProps) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = Object.fromEntries(new FormData(event.currentTarget)) as Form
    lastName = form.doctor ?? form.entered_by ?? lastName
    setBusy(true)
    setError('')
    try {
      await onSave(form)
      onClose()
    } catch (problem) {
      setError((problem as Error).message)
      setBusy(false)
    }
  }
  return (
    <Dialog title={title} onClose={onClose}>
      <form onSubmit={submit}>
        {children}
        {error && <p className="form-error" role="alert">{error}</p>}
        <div className="actions">
          <button className="primary" disabled={busy}><Check size={18} />{busy ? 'Saving…' : action}</button>
          <button type="button" onClick={onClose}>Cancel</button>
        </div>
      </form>
    </Dialog>
  )
}

const Doctor = () => (
  <label>Doctor’s name<input name="doctor" required maxLength={100} defaultValue={lastName} /></label>
)

const EnteredBy = () => (
  <label>Your name<input name="entered_by" required maxLength={100} defaultValue={lastName} /></label>
)

// One medicine or procedure on each line. Commas work too.
const splitLines = (text: string) =>
  [...new Set(text.split(/[\n,]/).map((item) => item.trim()).filter(Boolean))]

const Treatment = ({ start }: { start?: string[] }) => (
  <label>
    Current medicines and recent procedures, one on each line
    <textarea name="exposures" required rows={6} defaultValue={start?.join('\n')}
      placeholder={'aspirin\ncontrast dye\ninsulin glargine 18 units'} />
  </label>
)

export function PatientDialog({ onClose, onSave }: { onClose: () => void; onSave: Save }) {
  return (
    <FormDialog title="Add a patient" action="Add patient" onClose={onClose}
      onSave={(form) => onSave({ ...form, age: Number(form.age), exposures: splitLines(form.exposures) })}>
      <p>Use invented details only. This demo is not ready for real patients.</p>
      <label>Patient’s name<input name="name" required maxLength={100} /></label>
      <div className="pair">
        <label>Age<input name="age" type="number" min={0} max={120} required /></label>
        <label>Sex<select name="sex"><option>female</option><option>male</option></select></label>
      </div>
      <label>Why they are here<textarea name="summary" required rows={2} maxLength={4000} /></label>
      <Treatment />
      <EnteredBy />
    </FormDialog>
  )
}

export function TreatmentDialog({ patient, onClose, onSave }: {
  patient: Person; onClose: () => void; onSave: Save
}) {
  return (
    <FormDialog title="Change current treatment" action="Save treatment" onClose={onClose}
      onSave={(form) => onSave({ entered_by: form.entered_by, exposures: splitLines(form.exposures) })}>
      <p>Memory compares this list with what {patient.name} was given before past problems.</p>
      <Treatment start={patient.exposures} />
      <EnteredBy />
    </FormDialog>
  )
}

export function ClearDialog({ alert, results, onClose, onSave }: {
  alert: Alert; results: Result[]; onClose: () => void; onSave: Save
}) {
  const [limited, setLimited] = useState(false)
  const rising = alert.trends[0] ? isRising(alert.trends[0].now) : true
  return (
    <FormDialog title={`Clear the ${alert.system} alert`} action="Clear alert" onClose={onClose}
      onSave={(form) => onSave({
        system: alert.system, doctor: form.doctor, note: form.note,
        limit: limited ? { test: form.test, side: form.side, value: Number(form.value) } : null,
      })}>
      <p>This covers only the results on screen now. New results can raise the alert again.</p>
      <Doctor />
      <label>Why it needs no action<textarea name="note" required rows={3} /></label>
      <label className="check">
        <input type="checkbox" checked={limited} onChange={(e) => setLimited(e.target.checked)} />
        Stay quiet until a limit is crossed
      </label>
      {limited && (
        <div className="limit">
          <label>Test<select name="test" defaultValue={alert.tests[0]}>
            {results.filter((row) => row.system === alert.system)
              .map((row) => <option key={row.name}>{row.name}</option>)}
          </select></label>
          <label>Goes<select name="side" defaultValue={rising ? 'above' : 'below'}>
            <option>below</option><option>above</option>
          </select></label>
          <label>Value<input name="value" type="number" step="any" required /></label>
        </div>
      )}
    </FormDialog>
  )
}

export function WrongDialog({ event, onClose, onSave }: {
  event: RememberedEvent; onClose: () => void; onSave: Save
}) {
  return (
    <FormDialog title="Mark this history as wrong" action="Mark as wrong" onClose={onClose}
      onSave={(form) => onSave({ body_system: event.body_system, date: event.date, ...form })}>
      <p>
        {capital(event.what_happened)}, {showDate(event.date)}. It will stop raising alerts for this
        patient. You can undo this later.
      </p>
      <Doctor />
      <label>What is wrong<textarea name="note" required rows={3}
        placeholder="For example, this note belongs to another patient" /></label>
    </FormDialog>
  )
}

export function ResultsDialog({ tests, onClose, onSave }: {
  tests: TestInfo[]; onClose: () => void; onSave: Save
}) {
  const [rows, setRows] = useState([0])
  const [conflict, setConflict] = useState(false) // a different number is already saved
  return (
    <FormDialog title="Add results" action="Add results" onClose={onClose}
      onSave={async (form) => {
        const values: Record<string, number> = {}
        for (const row of rows) {
          const name = form[`test${row}`]
          if (name in values) throw new Error(`${capital(name)} is entered twice. Keep one of them.`)
          values[name] = Number(form[`value${row}`])
        }
        try {
          await onSave({ date: form.date, values, entered_by: form.entered_by, replace: 'replace' in form })
        } catch (problem) {
          if (problem instanceof ApiError && problem.status === 409) setConflict(true)
          throw problem
        }
      }}>
      <label>Date of the results<input name="date" type="date" required defaultValue={today()} /></label>
      {rows.map((row) => (
        <div className="result-row" key={row}>
          <label>Test<select name={`test${row}`} defaultValue={tests[row % tests.length]?.name}>
            {tests.map((t) => <option key={t.name} value={t.name}>{capital(t.name)} ({showUnit(t.unit)})</option>)}
          </select></label>
          <label>Value<input name={`value${row}`} type="number" step="any" required /></label>
        </div>
      ))}
      <button type="button" className="ghost" onClick={() => setRows([...rows, rows.at(-1)! + 1])}>
        <Plus size={17} />Add another test
      </button>
      <EnteredBy />
      {conflict && (
        <label className="check"><input type="checkbox" name="replace" />Replace the saved number</label>
      )}
    </FormDialog>
  )
}

export function NoteDialog({ practice, onClose, onSave }: {
  practice: boolean; onClose: () => void; onSave: Save
}) {
  return (
    <FormDialog title="Add a note" action="Add note" onClose={onClose} onSave={onSave}>
      {practice && <p>Practice mode saves this note, but cannot understand it. Live mode can.</p>}
      <label>Date it happened<input name="date" type="date" required defaultValue={today()} /></label>
      <label>What happened<textarea name="text" required rows={5} maxLength={4000} /></label>
      <EnteredBy />
    </FormDialog>
  )
}

export function HandoverDialog({ note, onClose }: { note: HandoverNote; onClose: () => void }) {
  const [copied, setCopied] = useState('')
  async function copy() {
    try {
      await navigator.clipboard.writeText([note.title, note.summary, ...note.points].join('\n'))
      setCopied('Copied')
    } catch {
      setCopied('Select the text and press Cmd + C')
    }
  }
  return (
    <Dialog title="Handover note" onClose={onClose}>
      <p><strong>{note.title}.</strong> {note.summary}</p>
      <ul className="handover">{note.points.map((point) => <li key={point}>{point}</li>)}</ul>
      <div className="actions">
        <button className="primary" onClick={copy}><Copy size={18} />{copied || 'Copy note'}</button>
      </div>
    </Dialog>
  )
}
