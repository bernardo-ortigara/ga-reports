import { TriangleAlert } from "lucide-react";
import { Suspense } from "react";

import { ServiceAccountBox, ServiceAccountBoxSkeleton } from "./service-account-box";

const sections = [
  { id: "o-que-faz", title: "O que a ferramenta faz" },
  { id: "adicionar-cliente", title: "Adicionar um cliente" },
  { id: "dia-5", title: "Todo dia 5" },
  { id: "falhas", title: "Quando um envio falha" },
  { id: "reenviar", title: "Reenviar um relatório" },
  { id: "desativar", title: "Desativar um cliente" },
  { id: "acesso-equipe", title: "Dar acesso a alguém da equipe" },
] as const;

type SectionId = (typeof sections)[number]["id"];

/**
 * Help page (no Figma frame: styled like "Clientes" and "Cliente").
 * Everything is static except the service account email, which streams in.
 */
export default function HelpPage() {
  return (
    <div className="flex max-w-[720px] flex-col gap-8">
      <header className="flex flex-col gap-1">
        <h1 className="text-title-page text-foreground">Ajuda</h1>
        <p className="text-body-small text-muted-foreground">
          Como usar a ferramenta e adicionar um cliente
        </p>
      </header>

      <nav
        aria-labelledby="indice"
        className="flex flex-col gap-2 rounded-[18px] border border-border bg-card px-5 py-4"
      >
        <h2 id="indice" className="text-body font-medium text-foreground">
          Nesta página
        </h2>
        <ol className="flex flex-col gap-1">
          {sections.map(({ id, title }) => (
            <li key={id}>
              <InlineLink href={`#${id}`}>{title}</InlineLink>
            </li>
          ))}
        </ol>
      </nav>

      <Section id="o-que-faz">
        <p>Todo dia 5, a ferramenta envia o relatório do mês anterior por email, com um PDF anexo.</p>
        <p>Ele vai para os destinatários de cada cliente ativo.</p>
        <p>A agência recebe um resumo dos envios.</p>
      </Section>

      <Section id="adicionar-cliente">
        <Steps>
          <Step>
            <p>
              Encontre o <Strong>ID da propriedade</Strong>. No Google Analytics, abra{" "}
              <Path items={["Administrador", "Configurações da propriedade", "Detalhes da propriedade"]} />.
            </p>
            <p>
              Ele tem <Strong>só números</Strong>, como <Code>412345678</Code>.
            </p>
            <p className="flex items-start gap-2 rounded-[14px] bg-warning/14 px-3 py-2 text-warning">
              <TriangleAlert aria-hidden className="mt-0.5 size-4 shrink-0" />
              <span>
                Um código que começa com <Code>G-</Code> é o ID de medição, não este.
              </span>
            </p>
          </Step>
          <Step id="dar-acesso">
            <p>
              Dê acesso à conta do GA Reports. Abra{" "}
              <Path items={["Administrador", "Gerenciamento de acesso à propriedade"]} />, clique
              em <Strong>+</Strong> e em <Strong>Adicionar usuários</Strong>.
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
          <Step>
            <p>
              Cadastre o cliente. Em <Strong>Clientes</Strong>, clique em{" "}
              <Strong>Novo cliente</Strong>. Preencha nome, slug, ID da propriedade e
              destinatários. Clique em <Strong>Salvar</Strong>.
            </p>
          </Step>
          <Step>
            <p>
              Confira. Em <Strong>Pré-visualizar</Strong>, escolha o cliente e o mês passado. Se o
              relatório aparecer, está pronto.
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
          <Step>
            <p>
              Abra <Strong>Histórico</Strong> e filtre pelo status <Strong>Falhou</Strong>.
            </p>
          </Step>
          <Step>
            <p>
              Leia o motivo na coluna <Strong>Erro</Strong>.
            </p>
          </Step>
          <Step>
            <p>
              A causa mais comum é falta de permissão na propriedade. Refaça o{" "}
              <InlineLink href="#dar-acesso">passo 2 de Adicionar um cliente</InlineLink>.
            </p>
          </Step>
          <Step>
            <p>
              Depois de corrigir, reenvie em <Strong>Pré-visualizar</Strong>.
            </p>
          </Step>
        </Steps>
      </Section>

      <Section id="reenviar">
        <Steps>
          <Step>
            <p>
              Em <Strong>Pré-visualizar</Strong>, escolha o cliente e o mês.
            </p>
          </Step>
          <Step>
            <p>
              Clique em <Strong>Reenviar</Strong> e confirme.
            </p>
          </Step>
        </Steps>
        <p>
          O relatório vai de novo para <Strong>todos</Strong> os destinatários atuais do cliente.
        </p>
      </Section>

      <Section id="desativar">
        <Steps>
          <Step>
            <p>
              Em <Strong>Clientes</Strong>, abra o cliente.
            </p>
          </Step>
          <Step>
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
          <Step>
            <p>Peça ao administrador da ferramenta (hoje, o Bernardo).</p>
          </Step>
          <Step>
            <p>A pessoa entra com a conta Google liberada.</p>
          </Step>
        </Steps>
        <p className="text-caption">
          Para quem administra o deploy: a lista fica nas configurações do deploy. Veja{" "}
          <Code>docs/deploy.md</Code>, seção “Giving someone access”.
        </p>
      </Section>
    </div>
  );
}

function Section({ id, children }: { id: SectionId; children: React.ReactNode }) {
  const title = sections.find((section) => section.id === id)?.title;
  return (
    <section
      id={id}
      aria-labelledby={`${id}-titulo`}
      className="flex scroll-mt-6 flex-col gap-3 border-t border-border pt-6 text-body-small text-muted-foreground"
    >
      <h2 id={`${id}-titulo`} className="text-title-section text-foreground">
        {title}
      </h2>
      {children}
    </section>
  );
}

function Steps({ children }: { children: React.ReactNode }) {
  return <ol className="flex flex-col gap-4 [counter-reset:step]">{children}</ol>;
}

/** A numbered step; the number comes from a CSS counter on `Steps`. */
function Step({ id, children }: { id?: string; children: React.ReactNode }) {
  return (
    <li
      id={id}
      className="flex scroll-mt-6 gap-3 [counter-increment:step] before:flex before:size-6 before:shrink-0 before:items-center before:justify-center before:rounded-full before:bg-muted before:text-caption before:font-medium before:text-foreground before:content-[counter(step)]"
    >
      <div className="flex min-w-0 flex-1 flex-col gap-2 pt-0.5">{children}</div>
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
      className="rounded-sm text-body-small text-muted-foreground underline decoration-border underline-offset-4 transition-colors hover:text-foreground hover:decoration-current focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
    >
      {children}
    </a>
  );
}
