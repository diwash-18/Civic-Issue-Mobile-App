import { Category, ReportDetail, ReportList, ReportSummary, Ward } from '../types/reports';

export const mockWards: Ward[] = [
  { id: 1, municipality: 'Chandragiri Municipality', ward_no: 1, name: 'Thankot' },
  { id: 2, municipality: 'Chandragiri Municipality', ward_no: 2, name: 'Satungal' },
  { id: 3, municipality: 'Chandragiri Municipality', ward_no: 3, name: 'Naikap' },
];

export const mockCategories: Category[] = [
  { id: 1, name: 'Pothole / damaged road', severity: 2, sla_hours: 72 },
  { id: 2, name: 'Garbage not collected', severity: 2, sla_hours: 48 },
  { id: 3, name: 'Blocked or open drain / manhole', severity: 3, sla_hours: 24 },
];

const reports: ReportSummary[] = [
  {
    id: 101, ref_code: 'CIV-2026-000101', citizen_id: 4, category_id: 1, ward_id: 1,
    title: 'Pothole near Thankot road', description: 'Fictional sample pothole description.', latitude: '27.691000',
    longitude: '85.222000', address: 'Thankot sample road', status: 'IN_PROGRESS', priority: 'MEDIUM',
    suggested_priority: 'MEDIUM', near_sensitive: false, due_at: null, created_at: '2026-12-20T08:00:00Z',
    updated_at: '2026-12-22T08:00:00Z', resolved_at: null,
  },
  {
    id: 102, ref_code: 'CIV-2026-000102', citizen_id: 4, category_id: 3, ward_id: 2,
    title: 'Blocked drain at Satungal', description: 'Fictional monsoon drainage sample.', latitude: '27.684500',
    longitude: '85.238500', address: 'Satungal sample lane', status: 'SUBMITTED', priority: 'HIGH',
    suggested_priority: 'HIGH', near_sensitive: true, due_at: null, created_at: '2026-12-27T08:00:00Z',
    updated_at: '2026-12-27T08:00:00Z', resolved_at: null,
  },
];

export function mockReportList(page = 1, pageSize = 20): ReportList {
  const start = (page - 1) * pageSize;
  return { items: reports.slice(start, start + pageSize), page, page_size: pageSize, total: reports.length };
}

export function mockReportDetail(id: number): ReportDetail {
  const report = reports.find((item) => item.id === id) ?? reports[0];
  return {
    ...report,
    attachments: [],
    history: [{ id: 1, old_status: 'SUBMITTED', new_status: report.status, changed_by: 2, remark: 'Fictional sample status update', changed_at: report.updated_at }],
    support_count: 2,
    supported_by_me: false,
  };
}

export function mockCreateReport(input: { category_id: number; ward_id: number; title: string; description: string; latitude: number; longitude: number; address: string | null; near_sensitive: boolean }): ReportSummary {
  const category = mockCategories.find((item) => item.id === input.category_id) ?? mockCategories[0];
  const report: ReportSummary = {
    id: 1000 + reports.length,
    ref_code: `CIV-2026-${(1000 + reports.length).toString().padStart(6, '0')}`,
    citizen_id: 4,
    ...input,
    latitude: String(input.latitude),
    longitude: String(input.longitude),
    status: 'SUBMITTED',
    priority: category.severity === 3 ? 'HIGH' : category.severity === 2 ? 'MEDIUM' : 'LOW',
    suggested_priority: category.severity === 3 ? 'HIGH' : category.severity === 2 ? 'MEDIUM' : 'LOW',
    due_at: null,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    resolved_at: null,
  };
  reports.unshift(report);
  return report;
}
