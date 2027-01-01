import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { apiFetch } from "../lib/api";

const schema = z.object({
  full_name: z.string().min(2),
  email: z.string().email(),
  password: z.string().min(8),
  tenant_name: z.string().min(2),
  preferred_language: z.enum(["en", "ar"]),
});

type FormValues = z.infer<typeof schema>;

export default function Register() {
  const { refreshAuth } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState<string | null>(null);
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormValues>({ resolver: zodResolver(schema), defaultValues: { preferred_language: "en" } });

  const onSubmit = async (values: FormValues) => {
    setServerError(null);
    try {
      await apiFetch("/api/v1/auth/register", { method: "POST", body: JSON.stringify(values) });
      await refreshAuth();
      navigate("/");
    } catch (err) {
      setServerError(err instanceof Error ? err.message : "Registration failed");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <form onSubmit={handleSubmit(onSubmit)} className="w-full max-w-md bg-white rounded-xl shadow p-6 space-y-4">
        <h1 className="text-2xl font-semibold">Create account</h1>
        {serverError && <p className="text-red-600 text-sm">{serverError}</p>}
        <div>
          <label className="block text-sm mb-1">Full name</label>
          <input className="w-full border rounded px-3 py-2" {...register("full_name")} />
          {errors.full_name && <p className="text-red-600 text-sm">{errors.full_name.message}</p>}
        </div>
        <div>
          <label className="block text-sm mb-1">Email</label>
          <input className="w-full border rounded px-3 py-2" type="email" {...register("email")} />
          {errors.email && <p className="text-red-600 text-sm">{errors.email.message}</p>}
        </div>
        <div>
          <label className="block text-sm mb-1">Password</label>
          <input className="w-full border rounded px-3 py-2" type="password" {...register("password")} />
          {errors.password && <p className="text-red-600 text-sm">{errors.password.message}</p>}
        </div>
        <div>
          <label className="block text-sm mb-1">Clinic / practice name</label>
          <input className="w-full border rounded px-3 py-2" {...register("tenant_name")} />
          {errors.tenant_name && <p className="text-red-600 text-sm">{errors.tenant_name.message}</p>}
        </div>
        <div>
          <label className="block text-sm mb-1">Language</label>
          <select className="w-full border rounded px-3 py-2" {...register("preferred_language")}>
            <option value="en">English</option>
            <option value="ar">العربية</option>
          </select>
        </div>
        <button disabled={isSubmitting} className="w-full bg-teal-700 text-white rounded py-2 disabled:opacity-50">
          {isSubmitting ? "Creating..." : "Create account"}
        </button>
      </form>
    </div>
  );
}
