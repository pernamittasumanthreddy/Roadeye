import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { ArrowRight, KeyRound, ShieldCheck } from "lucide-react";
import { BrandLogo } from "@/components/BrandLogo";
import { useAuth } from "@/contexts/AuthContext";
import { api } from "@/services/api";

const loginSchema = z.object({
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(6, "Password must be at least 6 characters"),
});

const registerSchema = z.object({
  full_name: z.string().min(2, "Full name is required"),
  email: z.string().email("Enter a valid email"),
  phone: z.string().optional(),
  password: z.string().min(8, "Use at least 8 characters"),
});

const DEMO_ACCOUNTS = [
  { role: "Super Admin", email: "admin@roadeye.gov.in" },
  { role: "Commissioner", email: "commissioner@roadeye.gov.in" },
  { role: "Road Engineer", email: "engineer@roadeye.gov.in" },
  { role: "Field Inspector", email: "inspector@roadeye.gov.in" },
  { role: "Contractor", email: "contractor@roadeye.gov.in" },
  { role: "Analytics Officer", email: "analytics@roadeye.gov.in" },
];

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState("");
  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<z.infer<typeof loginSchema>>({ resolver: zodResolver(loginSchema) });

  const onSubmit = async (values: z.infer<typeof loginSchema>) => {
    setServerError("");
    try {
      await login(values.email, values.password);
      navigate("/app");
    } catch (err: any) {
      setServerError(err?.response?.data?.detail || "Unable to sign in. Check your credentials.");
    }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-12 bg-[#F5F2E9]">
      <div className="hidden lg:flex lg:col-span-6 relative bg-[#102B20] text-[#F5F2E9] flex-col justify-between p-12 overflow-hidden">
        <img
          src="/images/hero-road-inspection.jpg"
          alt="RoadEye corridor inspection"
          className="absolute inset-0 w-full h-full object-cover opacity-45"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-[#102B20] via-[#102B20]/70 to-[#102B20]/80" />
        <div className="relative z-10">
          <Link to="/"><BrandLogo light /></Link>
        </div>
        <div className="relative z-10 max-w-md">
          <div className="text-[11px] uppercase tracking-[0.22em] text-[#C8794B] font-semibold">
            Enterprise Access
          </div>
          <h1 className="font-editorial text-5xl font-semibold mt-2 leading-tight">
            See Every Road. Predict Every Risk.
          </h1>
          <p className="text-sm text-[#D7DFD3] mt-3 leading-relaxed">
            Role-based access control for municipal commissioners, civil engineers, field inspectors, contractors, and
            reporting officers.
          </p>
        </div>
        <div className="relative z-10 text-xs text-[#A8B7A3] flex items-center gap-2">
          <ShieldCheck className="w-4 h-4 text-[#C8794B]" />
          JWT session security with audit logging &amp; token rotation
        </div>
      </div>

      <div className="lg:col-span-6 flex items-center justify-center p-6 md:p-12">
        <div className="w-full max-w-md">
          <div className="lg:hidden mb-6"><BrandLogo /></div>
          <h2 className="font-editorial text-4xl font-semibold text-[#102B20]">Sign in to RoadEye</h2>
          <p className="text-sm text-[#5C635C] mt-1">Access the road intelligence workspace.</p>

          <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4">
            {serverError && (
              <div className="p-3 rounded-xl bg-[#A64B2A]/12 border border-[#A64B2A]/30 text-xs text-[#8E3516]">
                {serverError}
              </div>
            )}
            <div>
              <label className="block text-xs font-semibold text-[#102B20] mb-1">Email address</label>
              <input
                {...register("email")}
                type="email"
                placeholder="admin@roadeye.gov.in"
                className="w-full h-11 px-3.5 rounded-xl bg-white border border-[#D8D1C1] text-sm focus:outline-none focus:border-[#C8794B]"
              />
              {errors.email && <p className="text-xs text-[#A64B2A] mt-1">{errors.email.message}</p>}
            </div>
            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="text-xs font-semibold text-[#102B20]">Password</label>
                <Link to="/forgot-password" className="text-xs text-[#C8794B] hover:underline">Forgot password?</Link>
              </div>
              <input
                {...register("password")}
                type="password"
                placeholder="••••••••"
                className="w-full h-11 px-3.5 rounded-xl bg-white border border-[#D8D1C1] text-sm focus:outline-none focus:border-[#C8794B]"
              />
              {errors.password && <p className="text-xs text-[#A64B2A] mt-1">{errors.password.message}</p>}
            </div>
            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full h-11 rounded-full bg-[#102B20] hover:bg-[#17392B] text-[#F5F2E9] text-sm font-semibold inline-flex items-center justify-center gap-2 transition-colors disabled:opacity-60"
            >
              {isSubmitting ? "Signing in..." : "Sign In"} <ArrowRight className="w-4 h-4" />
            </button>
          </form>

          <div className="mt-6 re-surface p-4">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-[#5C635C] mb-2">
              Local Demo Accounts (Password: <code>RoadEye@2026!</code>)
            </div>
            <div className="grid grid-cols-2 gap-1.5">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.email}
                  type="button"
                  onClick={() => {
                    setValue("email", acc.email);
                    setValue("password", "RoadEye@2026!");
                  }}
                  className="text-left px-2.5 py-1.5 rounded-lg bg-white border border-[#E3DDD0] hover:border-[#C8794B] text-[11px] transition-colors"
                >
                  <div className="font-semibold text-[#102B20]">{acc.role}</div>
                  <div className="text-[#6F766F] truncate">{acc.email}</div>
                </button>
              ))}
            </div>
          </div>

          <p className="mt-5 text-xs text-center text-[#5C635C]">
            Public citizen account?{" "}
            <Link to="/register" className="text-[#C8794B] font-semibold hover:underline">Register here</Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export const RegisterPage: React.FC = () => {
  const { register: registerUser } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<z.infer<typeof registerSchema>>({ resolver: zodResolver(registerSchema) });

  const onSubmit = async (values: z.infer<typeof registerSchema>) => {
    setError("");
    try {
      await registerUser(values);
      navigate("/app");
    } catch (err: any) {
      setError(err?.response?.data?.email?.[0] || "Registration failed. Please verify your details.");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#F5F2E9] p-6">
      <div className="w-full max-w-md re-card p-8">
        <Link to="/" className="inline-block mb-6"><BrandLogo /></Link>
        <h1 className="font-editorial text-3xl font-semibold text-[#102B20]">Create Citizen Account</h1>
        <p className="text-xs text-[#5C635C] mt-1">Track reported road damages and submit repair feedback.</p>
        <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4">
          {error && <div className="p-3 rounded-xl bg-[#A64B2A]/12 text-xs text-[#8E3516]">{error}</div>}
          <div>
            <label className="block text-xs font-semibold mb-1">Full Name</label>
            <input {...register("full_name")} className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
            {errors.full_name && <p className="text-xs text-[#A64B2A] mt-1">{errors.full_name.message}</p>}
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Email</label>
            <input {...register("email")} type="email" className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
            {errors.email && <p className="text-xs text-[#A64B2A] mt-1">{errors.email.message}</p>}
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Phone (optional)</label>
            <input {...register("phone")} className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Password</label>
            <input {...register("password")} type="password" className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
            {errors.password && <p className="text-xs text-[#A64B2A] mt-1">{errors.password.message}</p>}
          </div>
          <button type="submit" disabled={isSubmitting} className="w-full h-11 rounded-full bg-[#102B20] text-[#F5F2E9] text-sm font-semibold">
            {isSubmitting ? "Creating account..." : "Create Account"}
          </button>
        </form>
        <p className="text-xs text-center text-[#5C635C] mt-4">
          Already registered? <Link to="/login" className="text-[#C8794B] font-semibold">Sign in</Link>
        </p>
      </div>
    </div>
  );
};

export const ForgotPasswordPage: React.FC = () => {
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [msg, setMsg] = useState("");

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await api.post("/auth/password-reset/", { email });
    setMsg(res.data.detail);
    if (res.data.dev_reset_token) setToken(res.data.dev_reset_token);
  };

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await api.post("/auth/password-reset/confirm/", { token, new_password: newPassword });
    setMsg(res.data.detail);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#F5F2E9] p-6">
      <div className="w-full max-w-md re-card p-8 space-y-5">
        <Link to="/" className="inline-block"><BrandLogo /></Link>
        <h1 className="font-editorial text-3xl font-semibold text-[#102B20] flex items-center gap-2">
          <KeyRound className="w-6 h-6 text-[#C8794B]" /> Reset Password
        </h1>
        {msg && <div className="p-3 rounded-xl bg-[#A8B7A3]/25 text-xs text-[#102B20]">{msg}</div>}
        <form onSubmit={requestReset} className="space-y-3">
          <input value={email} onChange={(e) => setEmail(e.target.value)} type="email" required placeholder="Registered email" className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
          <button type="submit" className="w-full h-10 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold">Issue Reset Token</button>
        </form>
        {token && (
          <form onSubmit={confirmReset} className="space-y-3 pt-4 border-t border-[#E3DDD0]">
            <div className="text-[11px] text-[#5C635C]">Dev-mode token issued automatically for local verification:</div>
            <input value={token} onChange={(e) => setToken(e.target.value)} className="w-full h-9 px-3 rounded-lg border border-[#D8D1C1] text-xs font-mono" />
            <input value={newPassword} onChange={(e) => setNewPassword(e.target.value)} type="password" minLength={8} required placeholder="New password (min 8 chars)" className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
            <button type="submit" className="w-full h-10 rounded-full bg-[#C8794B] text-white text-xs font-semibold">Update Password</button>
          </form>
        )}
        <Link to="/login" className="block text-center text-xs text-[#C8794B] font-semibold">Back to sign in</Link>
      </div>
    </div>
  );
};
