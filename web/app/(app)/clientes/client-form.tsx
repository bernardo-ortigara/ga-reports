"use client";

import { CircleAlert, Mail, Plus, X } from "lucide-react";
import Link from "next/link";
import { startTransition, useActionState, useId, useState } from "react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { slugify } from "@/lib/format";
import type { Client } from "@/lib/types";

import type { ClientField, ClientFormState } from "./actions";

/** Same rule as the API: something@domain.tld, no spaces. */
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const INITIAL_STATE: ClientFormState = { fieldErrors: {}, formError: null };

/** Figma Input "error" state: 1px destructive border, no ring. */
const INVALID_INPUT =
  "aria-invalid:border aria-invalid:border-destructive aria-invalid:ring-0 dark:aria-invalid:border-destructive dark:aria-invalid:ring-0";

type ClientFormProps = {
  /** Without a client the form creates one; with one it edits it. */
  client?: Client;
  action: (state: ClientFormState, formData: FormData) => Promise<ClientFormState>;
};

/**
 * Form of the frames "Cliente" and "Cliente / Novo". Recipients are kept
 * here and only sent, with the rest of the client, on "Salvar".
 */
export function ClientForm({ client, action }: ClientFormProps) {
  const [state, formAction, pending] = useActionState(action, INITIAL_STATE);
  const isNew = client === undefined;

  const [name, setName] = useState(client?.name ?? "");
  const [slug, setSlug] = useState(client?.slug ?? "");
  const [slugEdited, setSlugEdited] = useState(false);
  const [propertyId, setPropertyId] = useState(client?.ga_property_id ?? "");
  const [recipients, setRecipients] = useState(client?.recipients.map((r) => r.email) ?? []);
  const [newEmail, setNewEmail] = useState("");
  const [newEmailError, setNewEmailError] = useState<string | null>(null);
  // Fields changed since the API answered: their messages are hidden. Kept
  // with the answer it applies to, so the next answer shows all its errors.
  const [cleared, setCleared] = useState({ state, fields: [] as ClientField[] });

  function clearError(...fields: ClientField[]) {
    setCleared((current) => ({
      state,
      fields: current.state === state ? [...current.fields, ...fields] : fields,
    }));
  }

  function errorFor(field: ClientField): string | undefined {
    const hidden = cleared.state === state && cleared.fields.includes(field);
    return hidden ? undefined : state.fieldErrors[field];
  }

  function changeName(value: string) {
    setName(value);
    clearError("name");
    if (isNew && !slugEdited) {
      setSlug(slugify(value));
      clearError("slug");
    }
  }

  function changeRecipients(next: string[]) {
    setRecipients(next);
    clearError("recipients");
  }

  /** Adds the typed email. Returns the new list, or null when the email is invalid. */
  function addRecipient(): string[] | null {
    const email = newEmail.trim();
    if (!EMAIL_PATTERN.test(email)) {
      setNewEmailError("Email inválido");
      return null;
    }
    const next = recipients.some((r) => r.toLowerCase() === email.toLowerCase())
      ? recipients
      : [...recipients, email];
    changeRecipients(next);
    setNewEmail("");
    setNewEmailError(null);
    return next;
  }

  /**
   * An email still typed in the recipient field is added before saving;
   * an invalid one stops the save. Otherwise the form action runs as usual.
   */
  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    if (newEmail.trim() === "") {
      return;
    }
    event.preventDefault();
    const next = addRecipient();
    if (!next) {
      return;
    }
    const formData = new FormData(event.currentTarget);
    formData.delete("recipients");
    next.forEach((email) => formData.append("recipients", email));
    startTransition(() => formAction(formData));
  }

  const recipientsError = newEmailError ?? errorFor("recipients");

  return (
    <form action={formAction} onSubmit={handleSubmit} className="flex flex-col gap-6">
      <div className="flex items-start gap-6">
        <Card title="Dados do cliente" description="Nome, identificador e propriedade do Google Analytics.">
          <Field label="Nome" error={errorFor("name")}>
            {(props) => (
              <Input
                {...props}
                name="name"
                value={name}
                onChange={(event) => changeName(event.target.value)}
                placeholder="Ex.: Padaria Pão Quente"
                maxLength={200}
                autoComplete="off"
                className={INVALID_INPUT}
              />
            )}
          </Field>
          <Field label="Slug" hint="Identificador usado nos arquivos" error={errorFor("slug")}>
            {(props) => (
              <Input
                {...props}
                name={isNew ? "slug" : undefined}
                value={slug}
                onChange={(event) => {
                  setSlug(event.target.value);
                  setSlugEdited(true);
                  clearError("slug");
                }}
                readOnly={!isNew}
                placeholder="Ex.: padaria-pao-quente"
                maxLength={100}
                autoComplete="off"
                spellCheck={false}
                className={cn(INVALID_INPUT, !isNew && "cursor-default")}
              />
            )}
          </Field>
          <Field
            label="ID da propriedade GA4"
            hint="Só números. Fica em Administrador › Detalhes da propriedade."
            error={errorFor("ga_property_id")}
          >
            {(props) => (
              <Input
                {...props}
                name="ga_property_id"
                value={propertyId}
                onChange={(event) => {
                  setPropertyId(event.target.value);
                  clearError("ga_property_id");
                }}
                placeholder="Ex.: 412345678"
                inputMode="numeric"
                maxLength={32}
                autoComplete="off"
                className={INVALID_INPUT}
              />
            )}
          </Field>
        </Card>

        <Card title="Destinatários" description="Quem recebe o relatório por email todo dia 5.">
          <RecipientList
            emails={recipients}
            onRemove={(email) => changeRecipients(recipients.filter((r) => r !== email))}
          />
          {recipients.map((email) => (
            <input key={email} type="hidden" name="recipients" value={email} />
          ))}
          <div className="flex flex-col gap-2">
            <div className="flex items-start gap-2">
              <Input
                type="email"
                value={newEmail}
                onChange={(event) => {
                  setNewEmail(event.target.value);
                  setNewEmailError(null);
                  clearError("recipients");
                }}
                onKeyDown={(event) => {
                  if (event.key === "Enter") {
                    event.preventDefault();
                    addRecipient();
                  }
                }}
                placeholder="email@cliente.com.br"
                aria-label="Email do destinatário"
                aria-invalid={recipientsError ? true : undefined}
                aria-describedby={recipientsError ? "recipients-error" : undefined}
                autoComplete="off"
                className={cn("flex-1", INVALID_INPUT)}
              />
              <Button type="button" variant="outline" onClick={() => addRecipient()}>
                <Plus aria-hidden />
                Adicionar
              </Button>
            </div>
            {recipientsError && (
              <p id="recipients-error" className="text-caption text-destructive">
                {recipientsError}
              </p>
            )}
          </div>
        </Card>
      </div>

      {state.formError && (
        <Alert variant="destructive" className="flex items-center gap-3 px-4 py-3.5" role="alert">
          <CircleAlert aria-hidden className="size-4 shrink-0" />
          <div className="flex min-w-0 flex-1 flex-col gap-0.5">
            <AlertTitle className="text-body font-medium">Não foi possível salvar o cliente</AlertTitle>
            <AlertDescription className="text-body-small text-muted-foreground">
              {state.formError}
            </AlertDescription>
          </div>
        </Alert>
      )}

      <div className="flex justify-end gap-2">
        <Button variant="outline" className="text-foreground" asChild>
          <Link href="/clientes">Cancelar</Link>
        </Button>
        <Button type="submit" disabled={pending}>
          {pending ? "Salvando…" : "Salvar"}
        </Button>
      </div>
    </form>
  );
}

function Card({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: React.ReactNode;
}) {
  return (
    <section className="flex min-w-0 flex-1 flex-col gap-5 rounded-2xl border border-border bg-card shadow-glass-surface backdrop-blur-lg backdrop-saturate-150 p-6">
      <div className="flex flex-col gap-1">
        <h2 className="text-title-section text-foreground">{title}</h2>
        <p className="text-body-small text-muted-foreground">{description}</p>
      </div>
      {children}
    </section>
  );
}

type FieldInputProps = {
  id: string;
  "aria-invalid"?: true;
  "aria-describedby"?: string;
};

/** Label, input, then the error (if any) or the hint. */
function Field({
  label,
  hint,
  error,
  children,
}: {
  label: string;
  hint?: string;
  error?: string;
  children: (props: FieldInputProps) => React.ReactNode;
}) {
  const id = useId();
  const note = error ?? hint;
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={id} className="text-body font-medium text-foreground">
        {label}
      </label>
      {children({
        id,
        "aria-invalid": error ? true : undefined,
        "aria-describedby": note ? `${id}-note` : undefined,
      })}
      {note && (
        <p
          id={`${id}-note`}
          className={cn("text-caption", error ? "text-destructive" : "text-muted-foreground")}
        >
          {note}
        </p>
      )}
    </div>
  );
}

function RecipientList({
  emails,
  onRemove,
}: {
  emails: string[];
  onRemove: (email: string) => void;
}) {
  if (emails.length === 0) {
    return (
      <div className="rounded-xl border border-border p-4 text-body-small text-muted-foreground">
        Nenhum destinatário ainda. Adicione pelo menos um email.
      </div>
    );
  }
  return (
    <ul className="overflow-hidden rounded-xl border border-border">
      {emails.map((email) => (
        <li
          key={email}
          className="flex items-center gap-2.5 border-b border-border py-1.5 pr-1.5 pl-3.5 last:border-b-0"
        >
          <Mail aria-hidden className="size-4 shrink-0 text-muted-foreground" />
          <span className="min-w-0 flex-1 text-body break-all text-foreground">{email}</span>
          <Button
            type="button"
            variant="ghost"
            size="icon"
            aria-label={`Remover ${email}`}
            onClick={() => onRemove(email)}
          >
            <X aria-hidden />
          </Button>
        </li>
      ))}
    </ul>
  );
}
