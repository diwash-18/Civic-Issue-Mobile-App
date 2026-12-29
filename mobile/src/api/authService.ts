import { AuthTokens, User } from '../types/auth';
import { mockLogin, mockRegister } from '../mocks/authMock';
import { api } from './client';

const useMocks = () => process.env.EXPO_PUBLIC_USE_MOCKS === 'true';

export const authService = {
  async login(email: string, password: string): Promise<AuthTokens> {
    if (useMocks()) return mockLogin(email, password);
    const response = await api.post<AuthTokens>('/auth/login', { email, password });
    return response.data;
  },
  async register(fullName: string, email: string, phone: string | null, password: string): Promise<AuthTokens> {
    if (useMocks()) return mockRegister(fullName, email, password);
    const response = await api.post<AuthTokens>('/auth/register', { full_name: fullName, email, phone, password });
    return response.data;
  },
  async me(): Promise<User> {
    if (useMocks()) throw new Error('Mock profile is stored with the active session.');
    const response = await api.get<User>('/auth/me');
    return response.data;
  },
  async updateProfile(fullName: string, phone: string | null): Promise<User> {
    if (useMocks()) throw new Error('Mock profile editing is not implemented.');
    const response = await api.patch<User>('/auth/users/me', { full_name: fullName, phone });
    return response.data;
  },
  async changePassword(currentPassword: string, newPassword: string): Promise<void> {
    if (useMocks()) return;
    await api.post('/auth/password/change', { current_password: currentPassword, new_password: newPassword });
  },
  async logout(refreshToken: string): Promise<void> {
    if (useMocks()) return;
    await api.post('/auth/logout', { refresh_token: refreshToken });
  },
};
