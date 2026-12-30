import { api } from './client';
import { mockCategories, mockCreateReport, mockReportDetail, mockReportList, mockWards } from '../mocks/reportMocks';
import { Category, CreateReportInput, DashboardResponse, Department, DepartmentStaff, DuplicateCandidate, DuplicateCheckResponse, HotspotList, NotificationList, ReportDetail, ReportList, ReportSummary, Ward } from '../types/reports';

const useMocks = () => process.env.EXPO_PUBLIC_USE_MOCKS === 'true';

export const reportService = {
  async wards(): Promise<Ward[]> {
    if (useMocks()) return mockWards;
    return (await api.get('/wards')).data;
  },
  async categories(): Promise<Category[]> {
    if (useMocks()) return mockCategories;
    return (await api.get('/categories')).data;
  },
  async list(params: { page?: number; pageSize?: number; status?: string; ward?: number; category?: number; search?: string } = {}): Promise<ReportList> {
    if (useMocks()) return mockReportList(params.page, params.pageSize);
    const response = await api.get('/reports', { params: { page: params.page, page_size: params.pageSize, status: params.status, ward: params.ward, category: params.category, search: params.search } });
    return response.data;
  },
  async detail(id: number): Promise<ReportDetail> {
    if (useMocks()) return mockReportDetail(id);
    return (await api.get(`/reports/${id}`)).data;
  },
  async create(input: CreateReportInput): Promise<ReportSummary> {
    if (useMocks()) return mockCreateReport(input);
    return (await api.post('/reports', input)).data;
  },
  async checkDuplicates(input: CreateReportInput): Promise<DuplicateCheckResponse> {
    if (useMocks()) return { candidates: [], threshold: 0.40 };
    return (await api.post('/reports/check-duplicates', {
      category_id: input.category_id,
      title: input.title,
      description: input.description,
      latitude: input.latitude,
      longitude: input.longitude,
    })).data;
  },
  async reportDuplicates(reportId: number): Promise<DuplicateCandidate[]> {
    if (useMocks()) return [];
    return (await api.get(`/reports/${reportId}/duplicates`)).data;
  },
  async decideDuplicate(reportId: number, matchedId: number, decision: 'CONFIRMED' | 'DISMISSED'): Promise<ReportSummary> {
    if (useMocks()) return mockReportDetail(reportId);
    return (await api.patch(`/duplicates/${reportId}`, { matched_id: matchedId, decision })).data;
  },
  async dashboard(): Promise<DashboardResponse> {
    if (useMocks()) {
      return {
        summary: { total_reports: 300, submitted: 30, in_progress: 45, resolved: 70, closed: 55, rejected: 20, average_resolution_hours: 72, resolution_rate: 41.67, overdue_count: 12 },
        by_category: [{ label: 'Pothole / damaged road', count: 60 }, { label: 'Garbage not collected', count: 55 }],
        by_ward: [{ label: 'Thankot', count: 28 }, { label: 'Satungal', count: 25 }],
        by_status: [{ label: 'SUBMITTED', count: 30 }, { label: 'RESOLVED', count: 70 }],
        monthly_trend: [{ label: '2026-01', count: 25 }, { label: '2026-02', count: 28 }, { label: '2026-03', count: 31 }],
        three_month_forecast: 28,
      };
    }
    return (await api.get('/analytics/summary')).data;
  },
  async hotspots(page = 1, pageSize = 20): Promise<HotspotList> {
    if (useMocks()) {
      return {
        items: [{ cluster_id: 1, center_lat: 27.691, center_lon: 85.222, report_count: 18, top_category_id: 1, report_ids: [] }],
        page,
        page_size: pageSize,
        total: 1,
      };
    }
    return (await api.get('/analytics/hotspots', { params: { page, page_size: pageSize } })).data;
  },
  async uploadPhoto(reportId: number, uri: string, mimeType: string): Promise<void> {
    if (useMocks()) return;
    const form = new FormData();
    form.append('file', { uri, name: mimeType === 'image/png' ? 'photo.png' : 'photo.jpg', type: mimeType } as unknown as Blob);
    await api.post(`/reports/${reportId}/attachments`, form, { headers: { 'Content-Type': 'multipart/form-data' } });
  },
  async support(reportId: number) {
    if (useMocks()) return { supported: true, support_count: 3 };
    return (await api.post(`/reports/${reportId}/support`)).data;
  },
  async reply(reportId: number, reply: string): Promise<ReportSummary> {
    if (useMocks()) return mockReportDetail(reportId);
    return (await api.post(`/reports/${reportId}/reply`, { reply })).data;
  },
  async reopen(reportId: number): Promise<ReportSummary> {
    if (useMocks()) throw new Error('Mock reopening is available only on resolved reports.');
    return (await api.post(`/reports/${reportId}/reopen`)).data;
  },
  async feedback(reportId: number, rating: number, comment: string): Promise<void> {
    if (useMocks()) return;
    await api.post(`/reports/${reportId}/feedback`, { rating, comment: comment || null });
  },
  async changeStatus(reportId: number, status: string, remark?: string): Promise<ReportSummary> {
    if (useMocks()) return mockReportDetail(reportId);
    return (await api.patch(`/reports/${reportId}/status`, { status, remark: remark || null })).data;
  },
  async overridePriority(reportId: number, priority: 'LOW' | 'MEDIUM' | 'HIGH'): Promise<ReportSummary> {
    if (useMocks()) return mockReportDetail(reportId);
    return (await api.patch(`/reports/${reportId}/priority`, { priority })).data;
  },
  async assign(reportId: number, departmentId: number, staffId: number | null, note: string): Promise<ReportSummary> {
    if (useMocks()) return mockReportDetail(reportId);
    return (await api.post(`/reports/${reportId}/assign`, { department_id: departmentId, staff_id: staffId, note: note || null })).data;
  },
  async departments(): Promise<Department[]> {
    if (useMocks()) return [
      { id: 1, name: 'Roads', contact: 'roads@example.com', is_active: true },
      { id: 2, name: 'Sanitation', contact: 'sanitation@example.com', is_active: true },
    ];
    return (await api.get('/departments')).data;
  },
  async departmentStaff(departmentId: number): Promise<DepartmentStaff[]> {
    if (useMocks()) return [{ id: 3, full_name: 'Ramesh Staff', email: 'staff@example.com', department_id: departmentId, is_active: true }];
    return (await api.get(`/departments/${departmentId}/staff`)).data;
  },
  async staffTasks(): Promise<ReportList> {
    if (useMocks()) return mockReportList();
    return (await api.get('/staff/tasks')).data;
  },
  async staffStatus(reportId: number, status: 'IN_PROGRESS' | 'ON_HOLD' | 'RESOLVED', remark: string): Promise<ReportSummary> {
    if (useMocks()) return mockReportDetail(reportId);
    return (await api.patch(`/staff/reports/${reportId}/status`, { status, remark })).data;
  },
  async staffProof(reportId: number, uri: string, mimeType: string): Promise<void> {
    if (useMocks()) return;
    const form = new FormData();
    form.append('file', { uri, name: mimeType === 'image/png' ? 'proof.png' : 'proof.jpg', type: mimeType } as unknown as Blob);
    await api.post(`/staff/reports/${reportId}/proof`, form, { headers: { 'Content-Type': 'multipart/form-data' } });
  },
  async notifications(): Promise<NotificationList> {
    if (useMocks()) return { items: [], unread_count: 0, page: 1, page_size: 20, total: 0 };
    return (await api.get('/notifications')).data;
  },
  async markNotificationRead(notificationId: number) {
    if (useMocks()) return;
    await api.patch(`/notifications/${notificationId}`);
  },
};
