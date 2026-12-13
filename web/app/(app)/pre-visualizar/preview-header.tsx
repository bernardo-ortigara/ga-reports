/** Page header (Figma: "Page header", frame "Pré-visualizar"). */
export function PreviewHeader() {
  return (
    <header className="flex flex-col gap-1">
      <h1 className="text-title-page text-foreground">Pré-visualizar</h1>
      <p className="text-body-small text-muted-foreground">
        Veja o relatório como o cliente recebe e reenvie se precisar.
      </p>
    </header>
  );
}
