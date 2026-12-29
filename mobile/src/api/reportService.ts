import { api } from './client';
import { mockCategories, mockCreateReport, mockReportDetail, mockReportList, mockWards } from '../mocks/reportMocks';
import { Category, CreateReportInput, ReportDetail, ReportList, ReportSummary, Ward } from '../types/reports';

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
};
