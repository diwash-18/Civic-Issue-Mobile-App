export type UserRole = 'CITIZEN' | 'OFFICER' | 'STAFF' | 'ADMIN';

export interface User {
  id: number;
  full_name: string;
  email: string;
  phone: string | null;
  role: UserRole;
  ward_id: number | null;
  department_id: number | null;
  is_active: boolean;
  created_at: string;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: 'bearer';
  user: User;
}
