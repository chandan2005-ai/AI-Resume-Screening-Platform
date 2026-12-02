import { api } from './api';
import type { Job } from '../types';

export type JobPayload = Omit<Job, 'id' | 'postedAt' | 'applicants' | 'matchScore'>;

export interface JobSearchParams {
  search?: string;
  workplace?: string;
  type?: string;
  location?: string;
}

export const jobService = {
  async list(params?: JobSearchParams): Promise<Job[]> {
    const { data } = await api.get<Job[]>('/jobs', { params });
    return data;
  },
  async listMine(): Promise<Job[]> {
    const { data } = await api.get<Job[]>('/recruiter/jobs');
    return data;
  },
  async get(id: string | number): Promise<Job> {
    const { data } = await api.get<Job>(`/jobs/${id}`);
    return data;
  },
  async create(payload: JobPayload): Promise<Job> {
    const { data } = await api.post<Job>('/jobs', payload);
    return data;
  },
};
