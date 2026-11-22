export interface User { id: string; username: string; email: string; avatar: string; created_at: number }
export interface Rank { rank: number; user_id: string; username: string; avatar: string; score: number; accuracy: number; duration_ms: number; played_at: number }
export interface Ranking { items: Rank[]; total: number; my_rank: Rank | null; page: number; page_size: number; scope: string }
export interface Stats { valid_games: number; best_score: number; average_accuracy: number; all_time_rank: Rank | null; weekly_rank: Rank | null; achievements: string[] }
export class AccountError extends Error { constructor(message: string, public status: number) { super(message); } }
async function raw<T>(path: string, method = 'GET', body?: unknown, csrf?: string): Promise<T> {
  const response = await fetch(path, { method, credentials: 'same-origin', cache: 'no-store', headers: method === 'GET' ? {} : { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf ?? '' }, body: method === 'GET' ? undefined : JSON.stringify(body) });
  let result;
  try { result = await response.json(); } catch { throw new AccountError('服务暂不可用，请稍后重试', response.status); }
  if (!response.ok) {
    if (response.status === 401 && path !== '/api/auth/login') window.dispatchEvent(new Event('genescope-auth-expired'));
    throw new AccountError(result.error?.message ?? '请求失败，请重试', response.status);
  }
  return result.data as T;
}
export function currentUser() { return raw<{ user: User | null; csrf_token: string }>('/api/auth/me'); }
export async function accountApi<T>(path: string, body?: unknown): Promise<T> {
  if (body === undefined) return raw<T>(path);
  const session = await currentUser();
  return raw<T>(path, 'POST', body, session.csrf_token);
}
export const duration = (ms: number) => `${Math.floor(ms / 60000)}分${((ms % 60000) / 1000).toFixed(1)}秒`;
export const played = (ms: number) => new Intl.DateTimeFormat('zh-CN', { timeZone: 'Asia/Shanghai', dateStyle: 'short', timeStyle: 'short' }).format(ms);
