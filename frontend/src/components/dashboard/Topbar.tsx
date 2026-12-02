import { Menu } from 'lucide-react';
import { useAuth } from '../../hooks/useAuth';
import { initials } from '../../utils/format';

export function Topbar({ onMenuClick }: { onMenuClick: () => void }) {
  const { user } = useAuth();
  return <header className="topbar"><button className="icon-button mobile-menu" onClick={onMenuClick} aria-label="Open navigation"><Menu size={20} /></button><div className="topbar-search"><span>TalentMatch workspace</span></div><div className="topbar-right"><div className="topbar-user"><div className="avatar">{initials(user?.name || 'User')}</div><div><strong>{user?.name}</strong><span>{user?.role}</span></div></div></div></header>;
}
