export type ReportStatus =
  | 'SUBMITTED' | 'UNDER_REVIEW' | 'NEEDS_INFORMATION' | 'ASSIGNED'
  | 'IN_PROGRESS' | 'ON_HOLD' | 'RESOLVED' | 'CLOSED' | 'REJECTED' | 'REOPENED';

export type PriorityLevel = 'LOW' | 'MEDIUM' | 'HIGH';

export interface Ward {
  id: number;
  municipality: string;
  ward_no: number;
  name: string;
}

export interface Category {
  id: number;
  name: string;
  severity: number;
  sla_hours: number | null;
}

export interface ReportSummary {
  id: number;
  ref_code: string;
  citizen_id: number;
  category_id: number;
  ward_id: number;
  title: string;
  description: string;
  latitude: string;
  longitude: string;
  address: string | null;
  status: ReportStatus;
  priority: PriorityLevel | null;
  suggested_priority: PriorityLevel | null;
  near_sensitive: boolean;
  due_at: string | null;
  created_at: string;
  updated_at: string;
  resolved_at: string | null;
}

export interface ReportHistory {
  id: number;
  old_status: string;
  new_status: string;
  changed_by: number;
  remark: string | null;
  changed_at: string;
}

export interface ReportAttachment {
  id: number;
  file_path: string;
  mime_type: string;
  size_bytes: number;
  kind: 'BEFORE' | 'AFTER';
  created_at: string;
}

export interface ReportDetail extends ReportSummary {
  attachments: ReportAttachment[];
  history: ReportHistory[];
  support_count: number;
  supported_by_me: boolean;
}

export interface ReportList {
  items: ReportSummary[];
  page: number;
  page_size: number;
  total: number;
}

export interface CreateReportInput {
  category_id: number;
  ward_id: number;
  title: string;
  description: string;
  latitude: number;
  longitude: number;
  address: string | null;
  near_sensitive: boolean;
}

export interface Department {
  id: number;
  name: string;
  contact: string | null;
  is_active: boolean;
}

export interface DepartmentStaff {
  id: number;
  full_name: string;
  email: string;
  department_id: number | null;
  is_active: boolean;
}

export interface NotificationItem {
  id: number;
  user_id: number;
  report_id: number | null;
  message: string;
  is_read: boolean;
  created_at: string;
}

export interface NotificationList {
  items: NotificationItem[];
  unread_count: number;
  page: number;
  page_size: number;
  total: number;
}

export interface DuplicateCandidate {
  report_id: number;
  ref_code: string;
  title: string;
  status: ReportStatus;
  category_id: number;
  ward_id: number;
  latitude: number;
  longitude: number;
  similarity: number;
  distance_m: number;
}

export interface DuplicateCheckResponse {
  candidates: DuplicateCandidate[];
  threshold: number;
}

export interface CountItem {
  label: string;
  count: number;
}

export interface DashboardSummary {
  total_reports: number;
  submitted: number;
  in_progress: number;
  resolved: number;
  closed: number;
  rejected: number;
  average_resolution_hours: number | null;
  resolution_rate: number;
  overdue_count: number;
}

export interface DashboardResponse {
  summary: DashboardSummary;
  by_category: CountItem[];
  by_ward: CountItem[];
  by_status: CountItem[];
  monthly_trend: CountItem[];
  three_month_forecast: number;
}

export interface Hotspot {
  cluster_id: number;
  center_lat: number;
  center_lon: number;
  report_count: number;
  top_category_id: number | null;
  report_ids: number[];
}

export interface HotspotList {
  items: Hotspot[];
  page: number;
  page_size: number;
  total: number;
}
