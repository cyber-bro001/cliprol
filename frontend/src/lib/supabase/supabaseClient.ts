import {createClient} from '@supabase/supabase-js';

function requiredEnv(name: string, value: string | undefined): string {
  if (!value?.trim()) {
    throw new Error(`Missing required frontend environment variable: ${name}`);
  }
  return value.trim();
}

const supabaseUrl = requiredEnv('VITE_SUPABASE_URL', import.meta.env.VITE_SUPABASE_URL);
const publicAnonKey = requiredEnv('VITE_SUPABASE_ANON_KEY', import.meta.env.VITE_SUPABASE_ANON_KEY);

let parsedSupabaseUrl: URL;
try {
  parsedSupabaseUrl = new URL(supabaseUrl);
} catch {
  throw new Error('VITE_SUPABASE_URL must be a valid absolute URL.');
}

if (!['http:', 'https:'].includes(parsedSupabaseUrl.protocol)) {
  throw new Error('VITE_SUPABASE_URL must use HTTP or HTTPS.');
}

export const supabase = createClient(supabaseUrl, publicAnonKey);
