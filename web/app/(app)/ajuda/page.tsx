import { TriangleAlert } from "lucide-react";
import { Suspense } from "react";

import { ServiceAccountBox, ServiceAccountBoxSkeleton } from "./service-account-box";

const sections = [
  {
    id: "o-que-faz",
    title: "O que a ferramenta faz",
    description: "O envio mensal, em resumo.",
  },
  {
    id: "adicionar-cliente",
    title: "Adicionar um cliente",
    description: "Do Google Analytics ao primeiro relatório, em 4 passos.",
  },
  {
    id: "dia-5",
    title: "Todo dia 5",
    description: "O que acontece no envio automático.",
  },
  {
    id: "falhas",
    title: "Quando um envio falha",
    description: "Como achar o erro e corrigir.",
  },
  {
    id: "reenviar",
    title: "Reenviar um relatório",
    description: "Mandar de novo o relatório de um mês.",
  },
  {
    id: "desativar",
    title: "Desativar um cliente",
    description: "Parar o relatório sem perder os dados.",
  },
  {
    id: "acesso-equipe",
    title: "Dar acesso a alguém da equipe",
    description: "Quem pode entrar na ferramenta.",
  },
] as const;

type SectionId = (typeof sections)[number]["id"];

/**
 * Help page (no Figma frame: cards like "Dados do cliente" in "Cliente").
 * Wide screens: content on the left, sticky table of contents on the right.
 * Narrow screens: the table of contents goes back to the top.
 * Everything is static except the service account email, which streams in.
 */
export default function HelpPage() {
  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-col gap-1">
        <h1 className="text-title-page text-foreground">Ajuda</h1>
        <p className="text-body-small text-muted-foreground">
          Como usar a ferramenta e adicionar um cliente
        </p>
      </header>

      <div className="flex flex-col gap-6 xl:grid xl:grid-cols-[minmax(0,720px)_220px] xl:items-start xl:gap-8">
        <TableOfContents />

        <div className="flex min-w-0 flex-col gap-6 xl:col-start-1 xl:row-start-1">
          <Section id="o-que-faz">
            <p>
              Todo dia 5, a ferramenta envia o relatório do mês anterior por email, com um PDF
              anexo.
            </p>
            <p>Ele vai para os destinatários de cada cliente ativo.</p>
            <p>A agência recebe um resumo dos envios.</p>
          </Section>

          <Section id="adicionar-cliente">
            <Steps>
              <Step number={1}>
                <p>
                  Encontre o <Strong>ID da propriedade</Strong>. No Google Analytics, abra{" "}
                  <Path
                    items={["Administrador", "Configurações da propriedade", "Detalhes da propriedade"]}
                  />
                  .
                </p>
                <p>
                  Ele tem <Strong>só números</Strong>, como <Code>412345678</Code>.
                </p>
                <p className="flex items-start gap-2 rounded-xl bg-warning/14 px-3 py-2 text-warning">
                  <TriangleAlert aria-hidden className="size-4 shrink-0" />
                  <span>
                    Um código que começa com <Code>G-</Code> é o ID de medição, não este.
                  </span>
                </p>
              </Step>
              <Step number={2} id="dar-acesso">
                <p>
                  Dê acesso à conta do GA Reports. Abra{" "}
                  <Path items={["Administrador", "Gerenciamento de acesso à propriedade"]} />,
                  clique em <Strong>+</Strong> e em <Strong>Adicionar usuários</Strong>.
                </p>
                <p>Cole este email:</p>
                <Suspense fallback={<ServiceAccountBoxSkeleton />}>
                  <ServiceAccountBox />
                </Suspense>
                <p>
                  Escolha a função <Strong>Leitor</Strong>. Desmarque{" "}
                  <Strong>Notificar novos usuários por email</Strong>. Clique em{" "}
                  <Strong>Adicionar</Strong>.
                </p>
                <p>Sem esse acesso, o relatório do cliente falha todo mês.</p>
              </Step>
              <Step number={3}>
                <p>
                  Cadastre o cliente. Em <Strong>Clientes</Strong>, clique em{" "}
                  <Strong>Novo cliente</Strong>. Preencha nome, slug, ID da propriedade e
                  destinatários. Clique em <Strong>Salvar</Strong>.
                </p>
              </Step>
              <Step number={4}>
                <p>
                  Confira. Em <Strong>Pré-visualizar</Strong>, escolha o cliente e o mês passado.
                  Se o relatório aparecer, está pronto.
                </p>
              </Step>
            </Steps>
          </Section>

          <Section id="dia-5">
            <p>O envio começa sozinho. Ninguém precisa fazer nada.</p>
            <p>Cada cliente ativo recebe o relatório do mês anterior.</p>
            <p>Um cliente que já recebeu o relatório do mês não recebe de novo.</p>
          </Section>

          <Section id="falhas">
            <Steps>
              <Step number={1}>
                <p>
                  Abra <Strong>Histórico</Strong> e filtre pelo status <Strong>Falhou</Strong>.
                </p>
              </Step>
              <Step number={2}>
                <p>
                  Leia o motivo na coluna <Strong>Erro</Strong>.
                </p>
              </Step>
              <Step number={3}>
                <p>
                  A causa mais comum é falta de permissão na propriedade. Refaça o{" "}
                  <InlineLink href="#dar-acesso">passo 2 de Adicionar um cliente</InlineLink>.
                </p>
              </Step>
              <Step number={4}>
                <p>
                  Depois de corrigir, reenvie em <Strong>Pré-visualizar</Strong>.
                </p>
              </Step>
            </Steps>
          </Section>

          <Section id="reenviar">
            <Steps>
              <Step number={1}>
                <p>
                  Em <Strong>Pré-visualizar</Strong>, escolha o cliente e o mês.
                </p>
              </Step>
              <Step number={2}>
                <p>
                  Clique em <Strong>Reenviar</Strong> e confirme.
                </p>
              </Step>
            </Steps>
            <p>
              O relatório vai de novo para <Strong>todos</Strong> os destinatários atuais do
              cliente.
            </p>
          </Section>

          <Section id="desativar">
            <Steps>
              <Step number={1}>
                <p>
                  Em <Strong>Clientes</Strong>, abra o cliente.
                </p>
              </Step>
              <Step number={2}>
                <p>
                  No fim da página, clique em <Strong>Desativar cliente</Strong> e confirme.
                </p>
              </Step>
            </Steps>
            <p>Ele deixa de receber o relatório mensal. Os dados e o histórico são mantidos.</p>
            <p>
              Para voltar, abra o cliente e clique em <Strong>Reativar cliente</Strong>.
            </p>
          </Section>

          <Section id="acesso-equipe">
            <Steps>
              <Step number={1}>
                <p>Peça ao administrador da ferramenta (hoje, o Bernardo).</p>
              </Step>
              <Step number={2}>
                <p>A pessoa entra com a conta Google liberada.</p>
              </Step>
            </Steps>
            <p className="border-t border-border pt-4 text-caption">
              Para quem administra o deploy: a lista fica nas configurações do deploy. Veja{" "}
              <Code>docs/deploy.md</Code>, seção “Giving someone access”.
            </p>
          </Section>
        </div>
      </div>
    </div>
  );
}

/** First in the DOM (top on narrow screens); right column and sticky on wide ones. */
function TableOfContents() {
  return (
    <nav
      aria-labelledby="indice"
      className="flex flex-col gap-3 rounded-2xl border border-border bg-card shadow-glass-surface backdrop-blur-lg backdrop-saturate-150 p-5 xl:sticky xl:top-[42px] xl:col-start-2 xl:row-start-1"
    >
      <h2 id="indice" className="text-body font-medium text-foreground">
        Nesta página
      </h2>
      <ol className="flex flex-col gap-1.5">
        {sections.map(({ id, title }) => (
          <li key={id}>
            <a
              href={`#${id}`}
              className="block rounded-sm text-body-small text-muted-foreground transition-colors hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
            >
              {title}
            </a>
          </li>
        ))}
      </ol>
    </nav>
  );
}

/** A card like "Dados do cliente" (frame "Cliente"): title, one-line description, content. */
function Section({ id, children }: { id: SectionId; children: React.ReactNode }) {
  const section = sections.find((item) => item.id === id);
  return (
    <section
      id={id}
      aria-labelledby={`${id}-titulo`}
      className="flex scroll-mt-[42px] flex-col gap-5 rounded-2xl border border-border bg-card shadow-glass-surface backdrop-blur-lg backdrop-saturate-150 p-6"
    >
      <div className="flex flex-col gap-1">
        <h2 id={`${id}-titulo`} className="text-title-section text-foreground">
          {section?.title}
        </h2>
        <p className="text-body-small text-muted-foreground">{section?.description}</p>
      </div>
      <div className="flex flex-col gap-3 text-body-small text-muted-foreground">{children}</div>
    </section>
  );
}

/**
 * Stepper: numbered circles joined by a line. The circles are decorative;
 * screen readers get the list itself ("item 2 of 4"). `role="list"` keeps
 * that in Safari, which drops list semantics when the bullets are hidden.
 */
function Steps({ children }: { children: React.ReactNode }) {
  return (
    <ol role="list" className="flex list-none flex-col">
      {children}
    </ol>
  );
}

function Step({
  number,
  id,
  children,
}: {
  number: number;
  id?: string;
  children: React.ReactNode;
}) {
  return (
    <li id={id} className="group/step relative flex scroll-mt-[42px] gap-3 pb-5 last:pb-0">
      <span
        aria-hidden
        className="absolute top-7 bottom-1 left-3 w-px -translate-x-1/2 bg-border group-last/step:hidden"
      />
      <span
        aria-hidden
        className="flex size-6 shrink-0 items-center justify-center rounded-full border border-border bg-muted text-caption font-medium text-foreground"
      >
        {number}
      </span>
      {/* pt-[3px]: centers the first line (18px) on the 24px circle. */}
      <div className="flex min-w-0 flex-1 flex-col gap-2 pt-[3px]">{children}</div>
    </li>
  );
}

function Strong({ children }: { children: React.ReactNode }) {
  return <strong className="font-medium text-foreground">{children}</strong>;
}

function Code({ children }: { children: React.ReactNode }) {
  return (
    <code className="rounded-[4px] bg-muted px-1 py-0.5 font-mono text-[0.95em] text-foreground">
      {children}
    </code>
  );
}

/** "Administrador → Configurações da propriedade → …" */
function Path({ items }: { items: string[] }) {
  return (
    <>
      {items.map((item, index) => (
        <span key={item}>
          {index > 0 && " → "}
          <Strong>{item}</Strong>
        </span>
      ))}
    </>
  );
}

function InlineLink({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <a
      href={href}
      className="rounded-sm text-muted-foreground underline decoration-border underline-offset-4 transition-colors hover:text-foreground hover:decoration-current focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
    >
      {children}
    </a>
  );
}
