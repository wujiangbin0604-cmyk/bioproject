import { useEffect, useState } from 'react';
import { Alert, Button, Empty, Pagination, Radio, Spin } from '@arco-design/web-react';
import { GlassCard } from '../../components/ui/GlassCard';
import { Icon } from '../../components/ui/Icon';
import { useAuth } from '../../accounts/AuthProvider';
import { accountApi, duration, played } from '../../accounts/api';
import type { Ranking } from '../../accounts/api';

export function LeaderboardCard({ bestScore, revision = 0 }: { bestScore: number; revision?: number }) {
  const { user, open } = useAuth();
  const [scope, setScope] = useState('all'), [page, setPage] = useState(1), [refresh, setRefresh] = useState(0);
  const [data, setData] = useState<Ranking | null>(null), [error, setError] = useState(''), [loading, setLoading] = useState(true);
  useEffect(() => {
    let alive = true; setLoading(true); setError(''); setData(null);
    accountApi<Ranking>(`/api/games/gene-hunter/leaderboard?scope=${scope}&page=${page}&page_size=5`).then(d => { if (alive) setData(d); }).catch(e => { if (alive) setError(e.message); }).finally(() => { if (alive) setLoading(false); });
    return () => { alive = false; };
  }, [scope, page, refresh, user?.id, revision]);
  return <GlassCard id="gh-leaderboard" className="gh-leaderboard" title={<><Icon name="trophy" /> 正式挑战排行榜</>} extra={<Button size="mini" onClick={() => setRefresh(x => x + 1)}>刷新</Button>}>
    <Radio.Group type="button" value={scope} onChange={value => { setScope(value); setPage(1); }} options={[{ label: '全站最佳', value: 'all' }, { label: '本周最佳', value: 'week' }]} />
    {error && <Alert type="error" content={error} action={<Button size="mini" onClick={() => setRefresh(x => x + 1)}>重试</Button>} />}
    <Spin loading={loading} style={{ display: 'block', minHeight: 80 }}><ol aria-label="正式排行榜">{data?.items.map(row => <li key={row.user_id} className={`gh-ranking-row ${row.user_id === user?.id ? 'gh-ranking-self' : ''}`}><span className={`gh-rank gh-ranking-top-${row.rank}`}>{row.rank}</span><span className="account-avatar" aria-hidden>{row.username.slice(0, 1)}</span><div><strong>{row.username}{row.user_id === user?.id ? '（我）' : ''}</strong><div className="gh-ranking-details">正确率 {(row.accuracy * 100).toFixed(1)}% · 用时 {duration(row.duration_ms)}<br />{played(row.played_at)}</div></div><b>{row.score.toLocaleString()}</b></li>)}</ol>{!loading && !error && !data?.items.length && <Empty description="还没有有效成绩，完成正式挑战来点亮榜单" />}</Spin>
    {data && data.total > 5 && <Pagination simple current={page} total={data.total} pageSize={5} onChange={setPage} />}
    <div className="gh-personal-best"><Icon name="user" size={16} /><span>我的当前排名</span><b>{data?.my_rank ? `第 ${data.my_rank.rank} 名 · ${data.my_rank.score.toLocaleString()} 分` : user ? '尚无本榜成绩' : '登录后查看'}</b></div>
    {!user && <Button type="text" onClick={() => open()}>登录后参加正式挑战</Button>}
    <p className="gh-muted">每人取最高有效分；同分依次比较用时、达成时间。周榜按上海时间周一00:00计算。</p>
    <p className="gh-muted">本机试玩最佳：{bestScore.toLocaleString()}（不进入榜单）</p>
  </GlassCard>;
}
