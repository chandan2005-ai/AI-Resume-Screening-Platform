import type { FormEvent } from 'react';
import { useState } from 'react';
import { ArrowLeft, BriefcaseBusiness, Eye, EyeOff, LockKeyhole, Mail, Sparkles } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';
import { toast } from 'sonner';
import { useAuth } from '../../hooks/useAuth';
import { Button } from '../../components/ui/Button';
import type { UserRole } from '../../types';
import { roleHomePath } from '../../features/authentication/roleHome';

export function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState<UserRole>('candidate');
  const [showPassword, setShowPassword] = useState(false);
  const { login, loading } = useAuth();
  const navigate = useNavigate();

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    try {
      const user = await login({ email, password, role });
      toast.success(`Welcome back, ${user.name.split(' ')[0]}!`);
      navigate(roleHomePath(user.role));
    } catch (error) {
      toast.error(error instanceof Error ? error.message : 'Unable to sign in.');
    }
  };

  return <div className="auth-page">
    <div className="auth-side-panel">
      <Link to="/" className="brand auth-brand"><span className="brand-mark"><BriefcaseBusiness size={18} /></span>talent<span className="brand-accent">match</span></Link>
      <div className="auth-side-content">
        <div className="hero-pill"><Sparkles size={14} /> YOUR CAREER, IN FOCUS</div>
        <h2>Good things happen when the <span>right people connect.</span></h2>
        <p>Find opportunities that value what you bring to the table.</p>
        <div className="auth-side-stat"><strong>Talent</strong><span>Skills, opportunities and hiring in one place.</span></div>
      </div>
      <span className="auth-side-footer">TalentMatch · Intelligent hiring, human potential.</span>
    </div>
    <div className="auth-main">
      <div className="auth-form-wrap">
        <Link to="/" className="back-home"><ArrowLeft size={15} /> Back to home</Link>
        <div className="auth-heading"><div className="eyebrow">WELCOME BACK</div><h1>Sign in to your account</h1><p>Use the email address and password registered with TalentMatch.</p></div>
        <div className="role-tabs">{(['candidate', 'recruiter', 'admin'] as UserRole[]).map((item) => <button type="button" key={item} className={role === item ? 'selected' : ''} onClick={() => setRole(item)}>{item}</button>)}</div>
        <form onSubmit={submit} className="auth-form">
          <label htmlFor="login-email">Email address</label>
          <div className="input-wrap"><Mail size={17} /><input id="login-email" type="email" autoComplete="username" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="you@example.com" required /></div>
          <label htmlFor="login-password">Password</label>
          <div className="input-wrap"><LockKeyhole size={17} /><input id="login-password" type={showPassword ? 'text' : 'password'} autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Enter your password" required minLength={8} /><button type="button" className="password-toggle" onClick={() => setShowPassword((visible) => !visible)} aria-label={showPassword ? 'Hide password' : 'Show password'}>{showPassword ? <EyeOff size={17} /> : <Eye size={17} />}</button></div>
          <Button type="submit" block loading={loading}>Sign in <ArrowLeft className="rotate-180" size={16} /></Button>
        </form>
        <div className="auth-switch">New to TalentMatch? <Link to="/register">Create an account</Link></div>
        <div className="auth-note"><strong>Account access</strong><span>Candidate accounts are available after registration. Recruiter accounts require administrator approval. Admin accounts are created from the backend terminal.</span></div>
      </div>
    </div>
  </div>;
}
