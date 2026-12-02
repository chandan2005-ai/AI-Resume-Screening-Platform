import { useQuery } from '@tanstack/react-query';
import { Activity, BriefcaseBusiness, FileText, Users, ArrowUpRight, UserCheck } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Link } from 'react-router-dom';
import { PageHeader } from '../../components/common/PageHeader';
import { StatCard } from '../../components/common/StatCard';
import { Card } from '../../components/ui/Card';
import { Badge } from '../../components/ui/Badge';
import { Loading } from '../../components/common/Loading';
import { adminService } from '../../services/adminService';

export function AdminDashboard() {
  const { data: users = [], isLoading: usersLoading } = useQuery({ queryKey: ['admin-users'], queryFn: adminService.users });
  const { data: stats, isLoading: statsLoading } = useQuery({ queryKey: ['admin-stats'], queryFn: adminService.stats });
  if (usersLoading || statsLoading || !stats) return <Loading />;

  return <>
    <PageHeader eyebrow="PLATFORM OVERVIEW" title="Your platform, in focus." description="A live view of accounts, opportunities and platform activity." />
    <div className="stats-grid">
      <StatCard label="Total users" value={String(stats.totalUsers)} change={`${stats.candidates} candidates · ${stats.recruiters} recruiters`} icon={Users} tone="blue" />
      <StatCard label="Active job posts" value={String(stats.activeJobs)} change="Currently published" icon={BriefcaseBusiness} tone="purple" />
      <StatCard label="Applications" value={String(stats.applications)} change="Submitted by candidates" icon={FileText} tone="green" />
      <StatCard label="Recruiters awaiting approval" value={String(stats.pendingRecruiters)} change="Requires administrator review" icon={UserCheck} tone="orange" />
    </div>
    <div className="admin-grid">
      <Card className="chart-card">
        <div className="card-heading"><div><div className="eyebrow">PLATFORM GROWTH</div><h3>New registrations</h3><p>Real account registrations by month</p></div><Badge tone="blue">Last 6 months</Badge></div>
        <div className="chart-area"><ResponsiveContainer width="100%" height="100%"><BarChart data={stats.registrations} barGap={8}><CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#edf0f4" /><XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fill: '#8993a3', fontSize: 12 }} /><YAxis allowDecimals={false} axisLine={false} tickLine={false} tick={{ fill: '#8993a3', fontSize: 12 }} /><Tooltip cursor={{ fill: '#f6f8fb' }} /><Bar dataKey="candidates" name="Candidates" fill="#6478e8" radius={[5, 5, 0, 0]} /><Bar dataKey="recruiters" name="Recruiters" fill="#a9b4f6" radius={[5, 5, 0, 0]} /></BarChart></ResponsiveContainer></div>
        <div className="chart-legend"><span><i className="legend-blue" /> Candidates</span><span><i className="legend-lilac" /> Recruiters</span></div>
      </Card>
      <Card className="admin-activity-card">
        <div className="card-heading"><div><div className="eyebrow">USER MANAGEMENT</div><h3>Recent accounts</h3></div><Link to="/admin/users" className="text-link">Manage <ArrowUpRight size={14} /></Link></div>
        {users.slice(0, 5).map((user) => <div className="admin-user-row" key={user.id}><div className="avatar">{user.name.split(' ').map((part) => part[0]).join('').slice(0, 2)}</div><div><strong>{user.name}</strong><span>{user.email}</span></div><Badge tone={user.status === 'active' ? 'green' : user.status === 'pending' ? 'amber' : 'red'}>{user.status || 'active'}</Badge></div>)}
        {users.length === 0 && <p className="muted-copy">No accounts have registered yet.</p>}
      </Card>
    </div>
  </>;
}
