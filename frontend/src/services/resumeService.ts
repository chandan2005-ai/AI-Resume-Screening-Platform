import { api } from './api';
import type { ResumeAnalysis } from '../types';

export const resumeService = {
  async upload(file: File): Promise<ResumeAnalysis> {
    const body = new FormData();
    body.append('resume', file);
    const { data } = await api.post<ResumeAnalysis>('/resumes/upload', body);
    return data;
  },
  async getLatest(): Promise<ResumeAnalysis | null> {
    const { data } = await api.get<ResumeAnalysis | null>('/resumes/latest');
    return data;
  },
};
