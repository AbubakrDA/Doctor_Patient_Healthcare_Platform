import { useAuth } from "../contexts/AuthContext";
import { useLang } from "../contexts/LangContext";
import { apiFetch } from "../lib/api";
import { useQuery } from "@tanstack/react-query";

export default function Dashboard() {
  const { token, logout } = useAuth();
  const { lang, setLang } = useLang();
  const me = useQuery({
    queryKey: ["me"],
    queryFn: () => apiFetch("/api/v1/auth/me", {}, token),
  });

  return (
    <div className="min-h-screen p-6">
      <header className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-semibold">Dashboard</h1>
        <div className="flex gap-2">
          <button onClick={() => setLang(lang === "en" ? "ar" : "en")} className="px-3 py-1 border rounded">
            {lang === "en" ? "العربية" : "English"}
          </button>
          <button onClick={logout} className="px-3 py-1 border rounded">Sign out</button>
        </div>
      </header>
      <section className="bg-white rounded-xl shadow p-6">
        <h2 className="text-lg font-medium mb-2">Account</h2>
        {me.isLoading && <p>Loading...</p>}
        {me.data && (
          <dl className="space-y-1 text-sm">
            <div><dt className="font-medium inline">Name: </dt><dd className="inline">{me.data.full_name}</dd></div>
            <div><dt className="font-medium inline">Email: </dt><dd className="inline">{me.data.email}</dd></div>
            <div><dt className="font-medium inline">Tenant: </dt><dd className="inline">{me.data.tenant_id}</dd></div>
          </dl>
        )}
      </section>
    </div>
  );
}
