import { AppSidebar } from "@/components/app-sidebar";

/** Pages behind the sidebar. The login page lives outside this group. */
export default function AppLayout({ children }: LayoutProps<"/">) {
  return (
    <div className="flex min-h-screen">
      <div className="sticky top-0 h-screen w-[250px] shrink-0 py-2.5 pl-2.5">
        <AppSidebar />
      </div>
      <main className="flex min-w-0 flex-1 flex-col px-9 pt-[42px] pb-10">{children}</main>
    </div>
  );
}
