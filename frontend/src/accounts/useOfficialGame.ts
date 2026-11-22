import { useEffect, useRef, useState } from 'react';
import { accountApi } from './api';
import type { Stats } from './api';
import { useAuth } from './AuthProvider';
import type { GeneHunterLevel, HunterState } from '../games/gene-hunter/types';
export interface Settlement { score: number; accuracy: number; duration_ms: number; stats: Stats }
interface Session { session_id: string; sequence: number; server_now: number; state: HunterState; levels: GeneHunterLevel[]; settlement?: Settlement }

export function useOfficialGame() {
  const { user, open } = useAuth();
  const [session, setSession] = useState<Session | null>(null), [pending, setPending] = useState(false), [error, setError] = useState('');
  const [settlement, setSettlement] = useState<Settlement | null>(null), [now, setNow] = useState(Date.now());
  const current = useRef(session), locked = useRef(false), offset = useRef(0), submitting = useRef(false);
  const accept = (s: Session) => { offset.current = s.server_now - Date.now(); current.current = s; setSession(s); setNow(Date.now()); if (s.settlement) { setSettlement(s.settlement); setError(''); } };
  const key = user ? `genescope-official-run:${user.id}` : '';
  const recover = async () => { if (current.current) accept(await accountApi<Session>(`/api/games/gene-hunter/session/${current.current.session_id}`)); };
  useEffect(() => {
    current.current = null; setSession(null); setSettlement(null); setError(''); submitting.current = false;
    if (!key) return;
    const id = sessionStorage.getItem(key);
    let alive = true;
    if (id) accountApi<Session>(`/api/games/gene-hunter/session/${encodeURIComponent(id)}`).then(s => { if (alive) accept(s); }).catch(() => { if (alive) sessionStorage.removeItem(key); });
    return () => { alive = false; };
  }, [key]);
  const startRun = async () => {
    if (!user) { open(); return false; }
    if (locked.current) return false;
    locked.current = true; setPending(true); setError('');
    try { const s = await accountApi<Session>('/api/games/gene-hunter/start', {}); accept(s); setSettlement(null); submitting.current = false; sessionStorage.setItem(key, s.session_id); return true; }
    catch (e) { setError(e instanceof Error ? e.message : '无法开始挑战'); return false; }
    finally { locked.current = false; setPending(false); }
  };
  const act = async (action: string, gene_id?: string) => {
    const s = current.current;
    if (!s || locked.current) return;
    locked.current = true; setPending(true); setError('');
    try { accept(await accountApi<Session>('/api/games/gene-hunter/action', { session_id: s.session_id, sequence: s.sequence, level_id: s.state.levelIndex + 1, action, ...(gene_id ? { gene_id } : {}) })); }
    catch (e) { setError(e instanceof Error ? e.message : '操作失败'); try { await recover(); } catch { /* Keep original error. */ } }
    finally { locked.current = false; setPending(false); }
  };
  const finishRun = async () => {
    if (!current.current || submitting.current) return;
    submitting.current = true; setPending(true); setError('');
    try { setSettlement(await accountApi<Settlement>('/api/games/gene-hunter/finish', { session_id: current.current.session_id })); }
    catch (e) { setError(e instanceof Error ? e.message : '结算失败，可重试或查看我的成绩'); try { await recover(); } catch { /* Keep recoverable error. */ } submitting.current = false; }
    finally { setPending(false); }
  };
  useEffect(() => { if (session?.state.phase === 'complete' && !settlement) void finishRun(); }, [session?.state.phase, settlement]);
  useEffect(() => {
    if (session?.state.phase !== 'playing') return;
    const timer = window.setInterval(() => {
      setNow(Date.now()); const s = current.current;
      if (s?.state.deadline && Date.now() + offset.current >= s.state.deadline && !locked.current) void act('finish');
    }, 100);
    return () => window.clearInterval(timer);
  }, [session?.state.phase, session?.state.levelIndex]);
  const state = session ? { ...session.state, remainingMs: session.state.deadline ? Math.max(0, session.state.deadline - now - offset.current) : session.state.remainingMs } : null;
  const game = session && state ? { state, level: session.levels[state.levelIndex], totalLevels: 5, progress: { version: 1 as const, bestScore: settlement?.stats.best_score ?? 0, levelStars: Object.fromEntries(state.history.map(h => [h.levelId, h.stars])) },
    selectGene: (id: string) => { void act('select', id); }, start: () => { void act('start'); }, finish: () => { void act('finish'); }, next: () => { void act('next'); }, restart: () => { void startRun(); } } : null;
  return { game, startRun, pending, error, settlement, finishRun, recover };
}
