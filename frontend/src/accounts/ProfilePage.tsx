import { useEffect, useState } from 'react';
import { Alert, Button, Descriptions, Empty, Spin, Table, Tag } from '@arco-design/web-react';
import { Link } from 'react-router-dom';
import { GlassCard } from '../components/ui/GlassCard';
import { useAuth } from './AuthProvider';
import { accountApi, duration, played } from './api';
import type { Stats } from './api';

interface RecordRow { id: string; score: number; accuracy: number; duration_ms: number; played_at: number; max_combo: number }
export default function ProfilePage() {
  const { user, loading: authLoading, open } = useAuth();
  const [stats, setStats] = useState<Stats | null>(null), [rows, setRows] = useState<RecordRow[]>([]), [total, setTotal] = useState(0);
  const [page, setPage] = useState(1), [loading, setLoading] = useState(false), [error, setError] = useState(''), [refresh, setRefresh] = useState(0);
  useEffect(() => {
    let alive = true;
    setStats(null); setRows([]);
    if (!user) return;
    setLoading(true); setError('');
    Promise.all([accountApi<Stats>('/api/games/gene-hunter/my-stats'), accountApi<{ items: RecordRow[]; total: number }>(`/api/users/me/game-history?page=${page}`)])
      .then(([s, h]) => { if (alive) { setStats(s); setRows(h.items); setTotal(h.total); } }).catch(e => { if (alive) setError(e.message); }).finally(() => { if (alive) setLoading(false); });
    return () => { alive = false; };
  }, [user?.id, page, refresh]);
  if (authLoading) return <Spin />;
  if (!user) return <GlassCard title="个人中心"><Empty description="登录后查看你的真实游戏成绩" /><Button type="primary" onClick={() => open()}>登录 / 注册</Button></GlassCard>;
  return <div className="workspace-page account-profile"><h1>个人中心</h1><p>每份成绩都来自已校验的正式挑战。</p>
    <GlassCard title={<><span className="account-avatar">{user.username.slice(0, 1)}</span> {user.username}</>}><Descriptions data={[{ label: '邮箱', value: user.email }, { label: '加入时间', value: played(user.created_at) }]} /><Link to="/games/gene-hunter">开始基因猎手挑战</Link></GlassCard>
    {error && <Alert type="error" content={error} action={<Button onClick={() => setRefresh(x => x + 1)}>重试</Button>} />}
    <Spin loading={loading} style={{ display: 'block' }}><div className="account-stat-grid">{[['最佳成绩', stats?.best_score?.toLocaleString()], ['有效挑战', stats?.valid_games], ['平均正确率', stats ? `${(stats.average_accuracy * 100).toFixed(1)}%` : undefined], ['全站 / 本周排名', `${stats?.all_time_rank?.rank ?? '—'} / ${stats?.weekly_rank?.rank ?? '—'}`]].map(([label, value]) => <GlassCard key={label} title={label}><strong>{value ?? '—'}</strong></GlassCard>)}</div></Spin>
    <GlassCard title="探索成就">{stats?.achievements.length ? stats.achievements.map(a => <Tag key={a} color="arcoblue">{a}</Tag>) : <p>完成一次正式挑战，即可解锁第一枚成就。</p>}</GlassCard>
    <GlassCard id="game-history" title="我的游戏成绩" extra={<Button onClick={() => setRefresh(x => x + 1)}>刷新</Button>}><Table rowKey="id" data={rows} loading={loading} scroll={{ x: 650 }} pagination={{ current: page, total, pageSize: 10, onChange: setPage }} columns={[{ title: '积分', dataIndex: 'score' }, { title: '正确率', render: (_, r) => `${(r.accuracy * 100).toFixed(1)}%` }, { title: '用时', render: (_, r) => duration(r.duration_ms) }, { title: '最大连击', dataIndex: 'max_combo' }, { title: '完成时间（上海）', render: (_, r) => played(r.played_at) }]} /></GlassCard>
  </div>;
}
