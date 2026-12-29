export interface AdminUser {
  id: number;
  full_name: string;
  email: string;
  phone: string | null;
  role: 'CITIZEN' | 'OFFICER' | 'STAFF' | 'ADMIN';
  ward_id: number | null;
  department_id: number | null;
  is_active: boolean;
  created_at: string;
}

export interface AdminDepartment {
  id: number;
  name: string;
  contact: string | null;
  is_active: boolean;
}

export interface AdminWard {
  id: number;
  municipality: string;
  ward_no: number;
  name: string;
}

export interface AdminCategory {
  id: number;
  name: string;
  severity: number;
  sla_hours: number | null;
  is_active: boolean;
  department_id: number | null;
}
