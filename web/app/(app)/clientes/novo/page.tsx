import { createClientAction } from "../actions";
import { ClientForm } from "../client-form";
import { ClientPageHeader } from "../client-page-header";

/** Figma: "Cliente / Novo". */
export default function NewClientPage() {
  return (
    <div className="flex flex-col gap-6">
      <ClientPageHeader
        title="Novo cliente"
        subtitle="Preencha os dados e adicione quem recebe o relatório."
      />
      <ClientForm action={createClientAction} />
    </div>
  );
}
