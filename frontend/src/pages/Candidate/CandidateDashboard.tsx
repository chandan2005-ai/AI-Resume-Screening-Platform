import { useQuery } from '@tanstack/react-query';
import { ArrowRight, BriefcaseBusiness, FileCheck2, FileUp, Sparkles, Target, TrendingUp } from 'lucide-react';
import { Link } from 'react-router-dom';
import { PageHeader } from '../../components/common/PageHeader';
import { StatCard } from '../../components/common/StatCard';
import { JobCard } from '../../components/common/JobCard';
import { Card } from '../../components/ui/Card';
import { Button } from '../../components/ui/Button';
import { Badge } from '../../components/ui/Badge';
import { Loading } from '../../components/common/Loading';
import { useAuth } from '../../hooks/useAuth';
import { jobService } from '../../services/jobService';
import { applicationService } from '../../services/applicationService';
import { resumeService } from '../../services/resumeService';
import { greeting } from '../../utils/format';

export function CandidateDashboard() {
  const { user } = useAuth();
  const { data: jobs = [], isLoading: jobsLoading } = useQuery({ queryKey: ['jobs'], queryFn: () => jobService.list() });
  const { data: applications = [], isLoading: applicationsLoading } = useQuery({ queryKey: ['applications'], queryFn: applicationService.listMine });
  const { data: resume } = useQuery({ queryKey: ['resume-latest'], queryFn: resumeService.getLatest });
  if (jobsLoading || applicationsLoading) return <Loading />;

  const recommended = [...jobs].sort((first, second) => (second.matchScore ?? 0) - (first.matchScore ?? 0)).slice(0, 3);
  const shortlisted = applications.filter((application) => application.status === 'Shortlisted').length;
  const firstName = user?.name.split(' ')[0] || 'there';

  return <>
    <PageHeader eyebrow="CANDIDATE WORKSPACE" title={`${greeting()}, ${firstName}.`} description="Here’s what’s happening with your career journey today." action={<Link to="/candidate/resume"><Button><FileUp size={16} /> Update resume</Button></Link>} />
    <div className="stats-grid">
      <StatCard label="Open opportunities" value={String(jobs.length)} change="Currently accepting applications" icon={Target} tone="blue" />
      <StatCard label="Applications sent" value={String(applications.length).padStart(2, '0')} change="Your submitted applications" icon={BriefcaseBusiness} tone="purple" />
      <StatCard label="Resume status" value={resume ? 'Uploaded' : 'Missing'} change={resume ? `Updated ${resume.uploadedAt}` : 'Upload a resume to get matches'} icon={TrendingUp} tone="green" />
      <StatCard label="Shortlisted" value={String(shortlisted).padStart(2, '0')} change="Applications marked shortlisted" icon={FileCheck2} tone="orange" />
    </div>
    <div className="dashboard-grid dashboard-grid-main">
      <div className="dashboard-column"><div className="section-title-row"><div><div className="eyebrow">CURATED FOR YOU</div><h2>{resume ? 'Top job matches' : 'Latest opportunities'}</h2></div><Link to="/jobs" className="text-link">Explore all <ArrowRight size={15} /></Link></div><div className="recommended-jobs">{recommended.map((job) => <JobCard key={job.id} job={job} />)}{recommended.length === 0 && <Card><p className="muted-copy">No open jobs have been published yet. Check back soon.</p></Card>}</div></div>
      <div className="dashboard-column side-column">
        <Card className="resume-status-card"><div className="card-heading"><div><div className="eyebrow">YOUR PROFILE</div><h3>Resume readiness</h3></div><div className="round-icon"><Sparkles size={18} /></div></div>{resume ? <><div className="readiness-score"><strong>Ready</strong><Badge tone="green">Resume analysed</Badge></div><p>{resume.skills.length} skills identified · {resume.experience}</p></> : <><div className="readiness-score"><strong>Start here</strong><Badge tone="amber">No resume yet</Badge></div><p>Upload a PDF or DOCX resume to identify your skills and calculate role matches.</p></>}<Link to="/candidate/resume" className="text-link">{resume ? 'Review resume' : 'Upload resume'} <ArrowRight size={15} /></Link></Card>
        <Card className="activity-card"><div className="card-heading"><div><div className="eyebrow">RECENT ACTIVITY</div><h3>Application updates</h3></div><span className="live-dot" /></div>{applications.slice(0, 3).map((application) => <div className="activity-item" key={application.id}><div className="activity-logo">{application.company[0]}</div><div className="activity-text"><strong>{application.jobTitle}</strong><span>{application.company} · {application.appliedAt}</span></div><Badge tone={application.status === 'Shortlisted' ? 'green' : application.status === 'Under Review' ? 'blue' : 'neutral'}>{application.status}</Badge></div>)}{applications.length === 0 && <p className="muted-copy">Your submitted applications and their latest statuses will appear here.</p>}<Link to="/candidate/applications" className="activity-link">View applications <ArrowRight size={14} /></Link></Card>
      </div>
    </div>
  </>;
}
