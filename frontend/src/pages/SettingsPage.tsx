import { useEffect, useState, type FormEvent } from 'react';
import { useMutation } from '@tanstack/react-query';
import { Bell, LockKeyhole, UserRound } from 'lucide-react';
import { toast } from 'sonner';
import { PageHeader } from '../components/common/PageHeader';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { useAuth } from '../hooks/useAuth';
import { authService } from '../services/authService';

export function SettingsPage() {
  const { user, updateUser } = useAuth();
  const [name, setName] = useState(user?.name || '');
  const [email, setEmail] = useState(user?.email || '');
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const profileMutation = useMutation({
    mutationFn: () => authService.updateProfile({ name, email }),
    onSuccess: (updated) => { updateUser(updated); setName(updated.name); setEmail(updated.email); toast.success('Profile updated.'); },
    onError: (error) => toast.error(error instanceof Error ? error.message : 'Could not update profile.'),
  });
  const passwordMutation = useMutation({
    mutationFn: () => authService.updatePassword({ currentPassword, newPassword }),
    onSuccess: () => { setCurrentPassword(''); setNewPassword(''); setConfirmPassword(''); toast.success('Password updated.'); },
    onError: (error) => toast.error(error instanceof Error ? error.message : 'Could not update password.'),
  });

  useEffect(() => {
    setName(user?.name || '');
    setEmail(user?.email || '');
  }, [user?.name, user?.email]);

  const updatePassword = (event: FormEvent) => {
    event.preventDefault();
    if (newPassword.length < 8) { toast.error('New password must contain at least 8 characters.'); return; }
    if (newPassword !== confirmPassword) { toast.error('New password and confirmation do not match.'); return; }
    passwordMutation.mutate();
  };

  return <>
    <PageHeader eyebrow="PREFERENCES" title="Settings" description="Manage your profile and account security." />
    <div className="settings-layout">
      <Card className="settings-card"><div className="settings-section-heading"><div className="round-icon"><UserRound size={18} /></div><div><h3>Profile information</h3><p>Update the details associated with your account.</p></div></div><form onSubmit={(event) => { event.preventDefault(); profileMutation.mutate(); }}><div className="settings-fields"><div className="form-field"><label htmlFor="settings-name">Full name</label><input id="settings-name" value={name} onChange={(event) => setName(event.target.value)} maxLength={120} required /></div><div className="form-field"><label htmlFor="settings-email">Email address</label><input id="settings-email" type="email" value={email} onChange={(event) => setEmail(event.target.value)} required /></div><div className="form-field"><label>Account type</label><input value={user?.role || ''} disabled /></div></div><Button type="submit" loading={profileMutation.isPending}>Save changes</Button></form></Card>
      <Card className="settings-card"><div className="settings-section-heading"><div className="round-icon"><Bell size={18} /></div><div><h3>Notifications</h3><p>Notification toggles are currently local to this browser.</p></div></div>{['Application status updates', 'New job recommendations', 'Product and platform updates'].map((item, index) => <label className="toggle-row" key={item}><span>{item}</span><input type="checkbox" defaultChecked={index !== 2} /></label>)}</Card>
      <Card className="settings-card"><div className="settings-section-heading"><div className="round-icon"><LockKeyhole size={18} /></div><div><h3>Security</h3><p>Change your password using your current password.</p></div></div><form onSubmit={updatePassword} className="settings-fields"><div className="form-field"><label htmlFor="current-password">Current password</label><input id="current-password" type="password" autoComplete="current-password" value={currentPassword} onChange={(event) => setCurrentPassword(event.target.value)} required /></div><div className="form-field"><label htmlFor="new-password">New password</label><input id="new-password" type="password" autoComplete="new-password" value={newPassword} onChange={(event) => setNewPassword(event.target.value)} minLength={8} required /></div><div className="form-field"><label htmlFor="confirm-password">Confirm new password</label><input id="confirm-password" type="password" autoComplete="new-password" value={confirmPassword} onChange={(event) => setConfirmPassword(event.target.value)} minLength={8} required /></div><Button type="submit" loading={passwordMutation.isPending}>Change password</Button></form></Card>
    </div>
  </>;
}
