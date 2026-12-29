import { api } from './client';
import { AdminCategory, AdminDepartment, AdminUser, AdminWard } from '../types/admin';

const useMocks = () => process.env.EXPO_PUBLIC_USE_MOCKS === 'true';

export const adminService = {
  async users(): Promise<AdminUser[]> {
    if (useMocks()) return [
      { id: 1, full_name: 'Sujan Admin', email: 'admin@example.com', phone: '+977-9800000001', role: 'ADMIN', ward_id: null, department_id: null, is_active: true, created_at: '2026-01-01T00:00:00Z' },
      { id: 2, full_name: 'Maya Officer', email: 'officer@example.com', phone: '+977-9800000002', role: 'OFFICER', ward_id: 1, department_id: null, is_active: true, created_at: '2026-01-01T00:00:00Z' },
    ];
    return (await api.get('/admin/users')).data.items;
  },
  async deactivateUser(userId: number): Promise<AdminUser> {
    if (useMocks()) throw new Error('Use the real API to deactivate an account.');
    return (await api.patch(`/admin/users/${userId}`, { is_active: false })).data;
  },
  async departments(): Promise<AdminDepartment[]> {
    if (useMocks()) return [{ id: 1, name: 'Roads', contact: 'roads@example.com', is_active: true }];
    return (await api.get('/admin/departments')).data.items;
  },
  async wards(): Promise<AdminWard[]> {
    if (useMocks()) return [{ id: 1, municipality: 'Chandragiri Municipality', ward_no: 1, name: 'Thankot' }];
    return (await api.get('/admin/wards')).data.items;
  },
  async categories(): Promise<AdminCategory[]> {
    if (useMocks()) return [{ id: 1, name: 'Pothole / damaged road', severity: 2, sla_hours: 72, is_active: true, department_id: 1 }];
    return (await api.get('/admin/categories')).data.items;
  },
  async audit() {
    if (useMocks()) return { items: [], total: 0 };
    return (await api.get('/admin/audit?page=1&page_size=20')).data;
  },
};
