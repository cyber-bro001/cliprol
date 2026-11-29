import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { supabase } from "../../lib/supabase/supabaseClient";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setLoading(true);
    setMessage(null);
    setError(null);
    try {
      const { error: requestError } = await supabase.auth.resetPasswordForEmail(email.trim(), {
        redirectTo: `${window.location.origin}/reset-password`,
      });
      if (requestError) throw requestError;
      setMessage("If an account exists for that email, a password reset link has been sent.");
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "Unable to send a reset link. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-6">
      <div className="w-full max-w-sm">
        <Link to="/" className="text-xl font-bold tracking-tight">Cliprol</Link>
        <h1 className="mt-10 text-2xl font-semibold tracking-tight">Reset your password</h1>
        <p className="mt-2 text-sm text-[var(--color-text-muted)]">Enter your account email and we will send you a password reset link.</p>
        <form onSubmit={submit} className="mt-8 flex flex-col gap-4">
          <label className="flex flex-col gap-2 text-xs font-medium uppercase tracking-wide text-[var(--color-text-muted)]">
            Email
            <input type="email" required autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)}
              className="rounded-[var(--radius-sm)] border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-3 text-sm text-[var(--color-text)]" />
          </label>
          {message && <p role="status" className="text-sm text-[var(--color-text-muted)]">{message}</p>}
          {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
          <button type="submit" disabled={loading} className="rounded-[var(--radius-sm)] bg-[var(--color-accent)] px-4 py-3 text-sm font-semibold text-[var(--color-bg)] disabled:opacity-50">
            {loading ? "Sending…" : "Send reset link"}
          </button>
        </form>
        <Link to="/login" className="mt-6 inline-block text-sm underline">Back to sign in</Link>
      </div>
    </div>
  );
}
