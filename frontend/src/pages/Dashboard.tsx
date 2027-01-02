import { useEffect } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { useLang } from "../contexts/LangContext";
import { ApiError, apiFetch } from "../lib/api";
import { useQuery } from "@tanstack/react-query";

export default function Dashboard() {
  const { logout } = useAuth();
  const { lang, setLang } = useLang();
  const me = useQuery({
    queryKey: ["me"],
    queryFn: () => apiFetch("/api/v1/auth/me"),
    retry: false,
  });

  useEffect(() => {
    if (me.error instanceof ApiError && me.error.status === 401) {
      void logout();
    }
  }, [me.error, logout]);

  return (
    <div className="min-h-screen p-6">
      <header className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-semibold">Dashboard</h1>
        <div className="flex gap-2">
          <Link to="/patients" className="px-3 py-1 bg-teal-700 text-white rounded">
            Patients
          </Link>
          <button onClick={() => setLang(lang === "en" ? "ar" : "en")} className="px-3 py-1 border rounded">
            {lang === "en" ? "العربية" : "English"}
          </button>
          <button onClick={() => void logout()} className="px-3 py-1 border rounded">Sign out</button>
        </div>
      </header>
      <section className="bg-white rounded-xl shadow p-6">
        <h2 className="text-lg font-medium mb-2">Account</h2>
        {me.isLoading && <p>Loading...</p>}
        {me.error instanceof ApiError && me.error.status === 403 && (
          <p className="text-red-600 text-sm">Access denied (403).</p>
        )}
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
