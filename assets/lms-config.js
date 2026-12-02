/* GrowUp AI LMS — public connection settings.
   The publishable key is meant to be public; every table is protected by Row Level Security. */
window.LMS_CONFIG = {
  url: 'https://wphklymkueqldtznhecg.supabase.co',
  key: 'sb_publishable_UeCUHFCm6Yt80VFW4HafxA_i8pjiDxv',
  totalDays: 50
};
window.LMS_DB = window.supabase.createClient(LMS_CONFIG.url, LMS_CONFIG.key, {
  auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true }
});
