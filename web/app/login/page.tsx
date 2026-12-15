import { CircleAlert } from "lucide-react";
import { Suspense } from "react";

import { Logo } from "@/components/logo";
import { Alert, AlertTitle } from "@/components/ui/alert";

import { GoogleSignInButton } from "./google-sign-in-button";

/** Code returned by `validateUserInfo` in lib/auth.ts. */
const EMAIL_NOT_ALLOWED = "email_not_allowed";

type LoginPageProps = {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
};

/** Figma: Login and Login / Não autorizado (page "V2"), a glass card (V2/Glass Panel). */
export default function LoginPage({ searchParams }: LoginPageProps) {
  return (
    <main className="flex min-h-screen items-center justify-center p-6">
      <div className="flex w-[440px] max-w-full flex-col items-center gap-8 rounded-[28px] border border-glass-border bg-glass px-11 pt-12 pb-10 shadow-glass-panel backdrop-blur-xl backdrop-saturate-180">
        <div className="flex flex-col items-center gap-2.5 text-center">
          <Logo size="lg" as="h1" />
          <p className="text-title-section text-muted-foreground">
            Relatórios mensais do Google Analytics
          </p>
        </div>
        <div
          aria-hidden
          className="h-px w-full bg-linear-to-r from-transparent via-white/35 to-transparent"
        />
        <div className="flex w-full flex-col gap-3.5">
          <Suspense fallback={<GoogleSignInButton label="Entrar com Google" />}>
            <LoginActions searchParams={searchParams} />
          </Suspense>
          <p className="text-center text-caption text-muted-foreground">
            Acesso restrito à equipe da agência.
          </p>
        </div>
      </div>
    </main>
  );
}

/** Any error other than EMAIL_NOT_ALLOWED shows the normal state. */
async function LoginActions({ searchParams }: LoginPageProps) {
  const { error } = await searchParams;

  if (error !== EMAIL_NOT_ALLOWED) {
    return <GoogleSignInButton label="Entrar com Google" />;
  }

  return (
    <>
      <Alert variant="destructive" className="flex items-center gap-3 px-4 py-3.5">
        <CircleAlert aria-hidden className="size-4 shrink-0" />
        <AlertTitle className="text-body font-medium">
          Este email não tem acesso. Fale com o administrador.
        </AlertTitle>
      </Alert>
      <GoogleSignInButton label="Entrar com outra conta" />
    </>
  );
}
