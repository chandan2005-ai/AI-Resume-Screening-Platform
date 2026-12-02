import type { FormEvent } from 'react';
import { useState } from 'react';
import { ArrowLeft, BriefcaseBusiness, Building2, Mail, UserRound, LockKeyhole } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import { toast } from 'sonner';
import { useAuth } from '../../hooks/useAuth';
import { Button } from '../../components/ui/Button';
import { roleHomePath } from '../../features/authentication/roleHome';

export function RegisterPage() {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState<'candidate' | 'recruiter'>('candidate');
  const [company, setCompany] = useState('');
  const { register, loading } = useAuth();
  const navigate = useNavigate();

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    try {
      const result = await register({ name, email, password, role, company: role === 'recruiter' ? company : undefined });
      if (result.requiresApproval) {
        toast.success('Recruiter request submitted. Sign in after an administrator approves your account.');
        navigate('/login', { replace: true });
        return;
      }
      toast.success('Your candidate account has been created.');
      navigate(roleHomePath(result.user.role));
    } catch (error) {
      toast.error(error instanceof Error ? error.message : 'Unable to create account.');
    }
  };

  return <div className="auth-page">
    <div className="auth-side-panel">
      <Link to="/" className="brand auth-brand"><span className="brand-mark"><BriefcaseBusiness size={18} /></span>talent<span className="brand-accent">match</span></Link>
      <div className="auth-side-content">
        <div className="hero-pill">✦ START WITH YOUR POTENTIAL</div>
        <h2>A better career move begins with <span>one simple step.</span></h2>
        <p>Create your profile and let better opportunities find their way to you.</p>
        <div className="auth-benefits"><span>✓ Intelligent skill matching</span><span>✓ Clear application tracking</span><span>✓ One profile, better discovery</span></div>
      </div>
      <span className="auth-side-footer">TalentMatch · Intelligent hiring, human potential.</span>
    </div>
    <div className="auth-main">
      <div className="auth-form-wrap">
        <Link to="/" className="back-home"><ArrowLeft size={15} /> Back to home</Link>
        <div className="auth-heading"><div className="eyebrow">CREATE YOUR PROFILE</div><h1>Join TalentMatch</h1><p>Choose how you want to use the platform.</p></div>
        <div className="role-tabs"><button type="button" className={role === 'candidate' ? 'selected' : ''} onClick={() => setRole('candidate')}>Candidate</button><button type="button" className={role === 'recruiter' ? 'selected' : ''} onClick={() => setRole('recruiter')}>Recruiter</button></div>
        <form className="auth-form" onSubmit={submit}>
          <label htmlFor="register-name">Full name</label>
          <div className="input-wrap"><UserRound size={17} /><input id="register-name" autoComplete="name" value={name} onChange={(event) => setName(event.target.value)} placeholder="Your full name" maxLength={120} required /></div>
          <label htmlFor="register-email">Email address</label>
          <div className="input-wrap"><Mail size={17} /><input id="register-email" type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="you@example.com" required /></div>
          {role === 'recruiter' && <><label htmlFor="register-company">Company name</label><div className="input-wrap"><Building2 size={17} /><input id="register-company" value={company} onChange={(event) => setCompany(event.target.value)} placeholder="Your organization" maxLength={180} required /></div></>}
          <label htmlFor="register-password">Password</label>
          <div className="input-wrap"><LockKeyhole size={17} /><input id="register-password" type="password" autoComplete="new-password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="At least 8 characters" minLength={8} required /></div>
          <label className="remember-label terms-label"><input type="checkbox" required /> I agree to the Terms of Service and Privacy Policy.</label>
          <Button type="submit" block loading={loading}>Create account <ArrowLeft className="rotate-180" size={16} /></Button>
        </form>
        <div className="auth-switch">Already have an account? <Link to="/login">Sign in</Link></div>
        <div className="auth-note"><strong>{role === 'recruiter' ? 'Administrator approval required' : 'Candidate access'}</strong><span>{role === 'recruiter' ? 'Your recruiter account will remain pending and cannot sign in until an administrator approves it.' : 'Candidate accounts are activated immediately after registration.'}</span></div>
      </div>
    </div>
  </div>;
}
