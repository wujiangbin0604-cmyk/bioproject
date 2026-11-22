import { createContext, useContext, useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import { Alert, Button, Dropdown, Form, Input, Menu, Message, Modal, Spin } from '@arco-design/web-react';
import { useNavigate } from 'react-router-dom';
import { accountApi, currentUser } from './api';
import type { User } from './api';

interface Auth { user: User | null; loading: boolean; refresh: () => Promise<void>; open: (mode?: 'login' | 'register') => void }
const Context = createContext<Auth | null>(null);
export function useAuth() { const value = useContext(Context); if (!value) throw new Error('AuthProvider missing'); return value; }
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null), [loading, setLoading] = useState(true);
  const [mode, setMode] = useState<'login' | 'register'>('login'), [visible, setVisible] = useState(false);
  const [busy, setBusy] = useState(false), [error, setError] = useState('');
  const [form] = Form.useForm();
  const refresh = async () => { try { setUser((await currentUser()).user); } finally { setLoading(false); } };
  const open = (next: 'login' | 'register' = 'login') => { setMode(next); setError(''); form.resetFields(); setVisible(true); };
  useEffect(() => {
    void refresh().catch(() => undefined);
    const focus = () => { void refresh().catch(() => undefined); };
    const expired = () => { setUser(null); open(); setError('登录状态已过期，请重新登录'); };
    window.addEventListener('focus', focus); window.addEventListener('genescope-auth-expired', expired);
    return () => { window.removeEventListener('focus', focus); window.removeEventListener('genescope-auth-expired', expired); };
  }, []);
  const submit = async (values: Record<string, string>) => {
    setBusy(true); setError('');
    try { const result = await accountApi<{ user: User }>(`/api/auth/${mode}`, values); setUser(result.user); setVisible(false); form.resetFields(); Message.success(mode === 'register' ? '注册成功，欢迎加入 GeneScope' : '登录成功'); }
    catch (e) { setError(e instanceof Error ? e.message : '网络异常，请重试'); } finally { setBusy(false); }
  };
  return <Context.Provider value={{ user, loading, refresh, open }}>{children}
    <Modal className="account-modal" title={mode === 'login' ? '登录 GeneScope' : '创建 GeneScope 账户'} visible={visible} footer={null} onCancel={() => { if (!busy) setVisible(false); }} style={{ width: 'min(440px, 94vw)' }}>
      <p className="account-intro">用同一个账户，记录你的每一次正式探索。</p>
      {error && <Alert type="error" content={error} style={{ marginBottom: 16 }} />}
      <Form form={form} layout="vertical" onSubmit={submit} key={mode}>
        {mode === 'register' && <Form.Item label="用户名" field="username" rules={[{ required: true, message: '请输入用户名' }, { match: /^[\p{L}\p{N}_]{3,24}$/u, message: '使用3–24个汉字、字母、数字或下划线' }]}><Input autoComplete="username" maxLength={24} placeholder="你的研究昵称" /></Form.Item>}
        <Form.Item label="邮箱" field="email" rules={[{ required: true, message: '请输入邮箱' }, { type: 'email', message: '请输入有效邮箱' }]}><Input autoComplete="email" maxLength={254} placeholder="name@example.com" /></Form.Item>
        <Form.Item label="密码" field="password" rules={[{ required: true, message: '请输入密码' }, ...(mode === 'register' ? [{ minLength: 12, message: '至少12位，包含字母和数字' }] : [])]}><Input.Password autoComplete={mode === 'login' ? 'current-password' : 'new-password'} maxLength={128} placeholder={mode === 'register' ? '12–128位，包含字母和数字' : '请输入密码'} /></Form.Item>
        {mode === 'register' && <Form.Item label="确认密码" field="confirm_password" rules={[{ required: true, message: '请再次输入密码' }, { validator: (value, callback) => { if (value !== form.getFieldValue('password')) callback('两次密码不一致'); else callback(); } }]}><Input.Password autoComplete="new-password" maxLength={128} /></Form.Item>}
        <Button type="primary" htmlType="submit" long loading={busy}>{mode === 'login' ? '登录' : '注册并登录'}</Button>
      </Form>
      <Button type="text" long disabled={busy} onClick={() => open(mode === 'login' ? 'register' : 'login')}>{mode === 'login' ? '还没有账户？创建账户' : '已有账户？返回登录'}</Button>
      {mode === 'register' && <p className="account-note">邮箱用于登录，本版本不提供邮箱验证或密码找回。请妥善保存密码。</p>}
    </Modal>
  </Context.Provider>;
}

export function AccountMenu() {
  const { user, loading, open, refresh } = useAuth(), navigate = useNavigate();
  const [busy, setBusy] = useState(false);
  if (loading) return <Spin size={18} />;
  if (!user) return <div className="account-entry"><Button type="text" onClick={() => open('login')}>登录</Button><Button type="primary" onClick={() => open('register')}>注册</Button></div>;
  const choose = async (key: string) => {
    if (key !== 'logout') { navigate(key); return; }
    if (busy) return;
    setBusy(true);
    try { await accountApi('/api/auth/logout', {}); await refresh(); Message.success('已退出登录'); }
    catch (e) { Message.error(e instanceof Error ? e.message : '退出失败'); } finally { setBusy(false); }
  };
  return <Dropdown trigger="click" droplist={<Menu onClickMenuItem={key => { void choose(key); }}><Menu.Item key="/account">个人中心</Menu.Item><Menu.Item key="/account?tab=history">我的游戏成绩</Menu.Item><Menu.Item key="logout" disabled={busy}>退出登录</Menu.Item></Menu>}><button className="user-menu-trigger" aria-label="用户菜单"><span className="account-avatar profile-avatar">{user.username.slice(0, 1)}</span><span className="account-nickname">{user.username}</span><span aria-hidden>⌄</span></button></Dropdown>;
}
