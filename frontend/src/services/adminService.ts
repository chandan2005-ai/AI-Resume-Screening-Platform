import { api } from './api';
import type { User } from '../types';

export interface AdminStats {
  totalUsers: number;
  candidates: number;
  recruiters: number;
  pendingRecruiters: number;
  activeJobs: number;
  applications: number;
  registrations: Array<{ month: string; candidates: number; recruiters: number }>;
}

export const adminService = {
  async users(): Promise<User[]> {
    const { data } = await api.get<User[]>('/admin/users');
    return data;
  },
  async stats(): Promise<AdminStats> {
    const { data } = await api.get<AdminStats>('/admin/stats');
    return data;
  },
  async updateUserStatus(id: number | string, status: 'active' | 'blocked'): Promise<void> {
    await api.patch(`/admin/users/${id}/status`, { status });
  },
};
