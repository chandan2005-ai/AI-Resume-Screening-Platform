import { api } from './api';
import type { AuthResponse, User, UserRole } from '../types';

export interface LoginPayload { email: string; password: string; role?: UserRole }
export interface RegisterPayload { name: string; email: string; password: string; role: 'candidate' | 'recruiter'; company?: string }
export interface RegistrationResponse {
  access_token?: string;
  user: User;
  approval_required?: boolean;
  message?: string;
}

export const authService = {
  async login(payload: LoginPayload): Promise<AuthResponse> {
    const { data } = await api.post<AuthResponse>('/auth/login', payload);
    return data;
  },
  async register(payload: RegisterPayload): Promise<RegistrationResponse> {
    const { data } = await api.post<RegistrationResponse>('/auth/register', payload);
    return data;
  },
  async me(): Promise<User> {
    const { data } = await api.get<User>('/auth/me');
    return data;
  },
  async updateProfile(payload: { name: string; email: string }): Promise<User> {
    const { data } = await api.patch<{ user: User }>('/auth/profile', payload);
    return data.user;
  },
  async updatePassword(payload: { currentPassword: string; newPassword: string }): Promise<void> {
    await api.patch('/auth/password', {
      current_password: payload.currentPassword,
      new_password: payload.newPassword,
    });
  },
};
