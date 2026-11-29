import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { supabase } from "../../lib/supabase/supabaseClient";

export default function ResetPasswordPage() {
  const navigate = useNavigate();
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [updated, setUpdated] = useState(false);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    if (password.length < 8) {
      setError("Use a password with at least 8 characters.");
      return;
    }
    if (password !== confirmation) {
      setError("The passwords do not match.");
      return;
    }
    setLoading(true);
    try {
      const { error: updateError } = await supabase.auth.updateUser({ password });
      if (updateError) throw updateError;
      setUpdated(true);
      window.setTimeout(() => navigate("/dashboard", { replace: true }), 1500);
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "Unable to update your password. Request a new reset link.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-6">
      <div className="w-full max-w-sm">
        <Link to="/" className="text-xl font-bold tracking-tight">Cliprol</Link>
        <h1 className="mt-10 text-2xl font-semibold tracking-tight">Choose a new password</h1>
        {updated ? <p role="status" className="mt-4 text-sm text-[var(--color-text-muted)]">Your password has been updated. Redirecting to your dashboard…</p> : (
          <form onSubmit={submit} className="mt-8 flex flex-col gap-4">
            <label className="flex flex-col gap-2 text-xs font-medium uppercase tracking-wide text-[var(--color-text-muted)]">
              New password
              <input type="password" required minLength={8} autoComplete="new-password" value={password} onChange={(event) => setPassword(event.target.value)}
                className="rounded-[var(--radius-sm)] border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-3 text-sm text-[var(--color-text)]" />
            </label>
            <label className="flex flex-col gap-2 text-xs font-medium uppercase tracking-wide text-[var(--color-text-muted)]">
              Confirm password
              <input type="password" required minLength={8} autoComplete="new-password" value={confirmation} onChange={(event) => setConfirmation(event.target.value)}
                className="rounded-[var(--radius-sm)] border border-[var(--color-border)] bg-[var(--color-surface)] px-4 py-3 text-sm text-[var(--color-text)]" />
            </label>
            {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
            <button type="submit" disabled={loading} className="rounded-[var(--radius-sm)] bg-[var(--color-accent)] px-4 py-3 text-sm font-semibold text-[var(--color-bg)] disabled:opacity-50">
              {loading ? "Updating…" : "Update password"}
            </button>
          </form>
        )}
        <Link to="/login" className="mt-6 inline-block text-sm underline">Back to sign in</Link>
      </div>
    </div>
  );
}
