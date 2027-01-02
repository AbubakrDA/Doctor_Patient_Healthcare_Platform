import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { apiFetch } from "../lib/api";

interface Patient {
  id: string;
  mrn: string;
  first_name: string;
  last_name: string;
  phone: string | null;
  gender: string | null;
  is_active: boolean;
}

export default function Patients() {
  const qc = useQueryClient();
  const [search, setSearch] = useState("");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [phone, setPhone] = useState("");
  const [error, setError] = useState<string | null>(null);

  const patients = useQuery<Patient[]>({
    queryKey: ["patients", search],
    queryFn: () => apiFetch(`/api/v1/patients${search ? `?q=${encodeURIComponent(search)}` : ""}`),
  });

  const createPatient = useMutation({
    mutationFn: () =>
      apiFetch("/api/v1/patients", {
        method: "POST",
        body: JSON.stringify({
          first_name: firstName,
          last_name: lastName,
          phone: phone || null,
        }),
      }),
    onSuccess: () => {
      setFirstName("");
      setLastName("");
      setPhone("");
      setError(null);
      void qc.invalidateQueries({ queryKey: ["patients"] });
    },
    onError: (err) => {
      setError(err instanceof Error ? err.message : "Failed to create patient");
    },
  });

  return (
    <div className="min-h-screen p-6 space-y-6">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Patients</h1>
        <Link to="/" className="px-3 py-1 border rounded text-sm">
          Back to Dashboard
        </Link>
      </header>

      <section className="bg-white rounded-xl shadow p-6 space-y-4">
        <h2 className="text-lg font-medium">Add Patient</h2>
        {error && <p className="text-red-600 text-sm">{error}</p>}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createPatient.mutate();
          }}
          className="grid grid-cols-1 md:grid-cols-4 gap-3"
        >
          <input
            className="border rounded px-3 py-2"
            placeholder="First name"
            value={firstName}
            onChange={(e) => setFirstName(e.target.value)}
            required
          />
          <input
            className="border rounded px-3 py-2"
            placeholder="Last name"
            value={lastName}
            onChange={(e) => setLastName(e.target.value)}
            required
          />
          <input
            className="border rounded px-3 py-2"
            placeholder="Phone"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
          />
          <button
            type="submit"
            disabled={createPatient.isPending}
            className="bg-teal-700 text-white rounded px-4 py-2 disabled:opacity-50"
          >
            {createPatient.isPending ? "Saving..." : "Add Patient"}
          </button>
        </form>
      </section>

      <section className="bg-white rounded-xl shadow p-6 space-y-4">
        <div className="flex items-center justify-between gap-4">
          <h2 className="text-lg font-medium">Patient Directory</h2>
          <input
            className="border rounded px-3 py-1.5 text-sm w-64"
            placeholder="Search name, MRN, phone..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        {patients.isLoading && <p className="text-sm">Loading...</p>}
        {patients.data && patients.data.length === 0 && (
          <p className="text-sm text-slate-500">No patients found.</p>
        )}
        {patients.data && patients.data.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left border-collapse">
              <thead>
                <tr className="border-b">
                  <th className="py-2 pr-4">MRN</th>
                  <th className="py-2 pr-4">Name</th>
                  <th className="py-2 pr-4">Phone</th>
                </tr>
              </thead>
              <tbody>
                {patients.data.map((p) => (
                  <tr key={p.id} className="border-b last:border-b-0">
                    <td className="py-2 pr-4 font-mono">{p.mrn}</td>
                    <td className="py-2 pr-4">{p.first_name} {p.last_name}</td>
                    <td className="py-2 pr-4">{p.phone || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
