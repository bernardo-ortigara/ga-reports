"use client";

import { Power } from "lucide-react";
import { useState, useTransition } from "react";

import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";

import { setClientActiveAction } from "../actions";

const DEACTIVATE_NOTE = "Ele deixa de receber relatórios. Os dados e o histórico são mantidos.";

type ClientActiveSectionProps = {
  clientId: number;
  name: string;
  active: boolean;
};

/**
 * "Desativar cliente" row of the frame "Cliente", with the dialog from
 * "Cliente / Confirmar desativação". An inactive client gets "Reativar
 * cliente", without a dialog. Only `active` is sent: unsaved form edits stay
 * in the form.
 */
export function ClientActiveSection({ clientId, name, active }: ClientActiveSectionProps) {
  const [open, setOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [pending, startTransition] = useTransition();

  function setActive(next: boolean) {
    setError(null);
    startTransition(async () => {
      const result = await setClientActiveAction(clientId, next);
      setOpen(false);
      setError(result.error);
    });
  }

  return (
    <section className="flex items-center gap-4 border-t border-border pt-5">
      <div className="flex min-w-0 flex-1 flex-col gap-0.5 text-muted-foreground">
        <h2 className="text-body font-medium">{active ? "Desativar cliente" : "Reativar cliente"}</h2>
        <p className="text-body-small">
          {active ? DEACTIVATE_NOTE : "Ele volta a receber o relatório todo dia 5."}
        </p>
        {error && (
          <p role="alert" className="text-caption text-destructive">
            {error}
          </p>
        )}
      </div>

      {active ? (
        <AlertDialog open={open} onOpenChange={setOpen}>
          <AlertDialogTrigger asChild>
            <Button variant="ghost" size="sm" className="text-destructive hover:text-destructive">
              <Power aria-hidden />
              Desativar cliente
            </Button>
          </AlertDialogTrigger>
          <AlertDialogContent>
            <AlertDialogHeader>
              <AlertDialogTitle>Desativar {name}?</AlertDialogTitle>
              <AlertDialogDescription>{DEACTIVATE_NOTE}</AlertDialogDescription>
            </AlertDialogHeader>
            <AlertDialogFooter>
              <AlertDialogCancel disabled={pending}>Cancelar</AlertDialogCancel>
              <AlertDialogAction
                disabled={pending}
                className="bg-destructive text-destructive-foreground hover:bg-destructive/90 dark:bg-destructive dark:hover:bg-destructive/90"
                onClick={(event) => {
                  // Keep the dialog open until the API answers.
                  event.preventDefault();
                  setActive(false);
                }}
              >
                Desativar
              </AlertDialogAction>
            </AlertDialogFooter>
          </AlertDialogContent>
        </AlertDialog>
      ) : (
        <Button
          variant="ghost"
          size="sm"
          className="text-foreground"
          disabled={pending}
          onClick={() => setActive(true)}
        >
          <Power aria-hidden />
          Reativar cliente
        </Button>
      )}
    </section>
  );
}
