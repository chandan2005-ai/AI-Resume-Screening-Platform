import { api } from './api';
import type { Application, Candidate } from '../types';

export const applicationService = {
  async listMine(): Promise<Application[]> {
    const { data } = await api.get<Application[]>('/applications/me');
    return data;
  },
  async apply(jobId: string | number): Promise<Application> {
    const { data } = await api.post<Application>('/applications', { job_id: jobId });
    return data;
  },
  async candidates(): Promise<Candidate[]> {
    const { data } = await api.get<Candidate[]>('/recruiter/candidates');
    return data;
  },
  async updateStatus(id: number | string, status: Application['status']): Promise<void> {
    await api.patch(`/recruiter/applications/${id}/status`, { status });
  },
};
