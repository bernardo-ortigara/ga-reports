/** Page header (Figma: "Page header", frame "Histórico"). */
export function HistoryHeader() {
  return (
    <header className="flex flex-col gap-1">
      <h1 className="text-title-page text-foreground">Histórico</h1>
      <p className="text-body-small text-muted-foreground">
        Envios dos relatórios mensais, do mais recente ao mais antigo.
      </p>
    </header>
  );
}
