import { AuthTokens, UserRole } from '../types/auth';

const roleAccounts: Record<UserRole, { email: string; name: string }> = {
  CITIZEN: { email: 'citizen1@example.com', name: 'Aarav Shrestha' },
  OFFICER: { email: 'officer@example.com', name: 'Maya Officer' },
  STAFF: { email: 'staff@example.com', name: 'Ramesh Staff' },
  ADMIN: { email: 'admin@example.com', name: 'Sujan Admin' },
};

export function mockLogin(email: string, password: string): AuthTokens {
  if (!email.trim() || !password.trim()) {
    throw new Error('Enter an email and password.');
  }
  const roleEntry = Object.entries(roleAccounts).find(([, account]) => account.email === email.trim().toLowerCase());
  if (!roleEntry) {
    throw new Error('Use a sample demo account shown on the login screen.');
  }
  const [role, account] = roleEntry as [UserRole, (typeof roleAccounts)[UserRole]];
  const user = {
    id: role === 'CITIZEN' ? 4 : role === 'OFFICER' ? 2 : role === 'STAFF' ? 3 : 1,
    full_name: account.name,
    email: account.email,
    phone: '+977-9800000000',
    role,
    ward_id: role === 'ADMIN' ? null : 1,
    department_id: role === 'STAFF' ? 1 : null,
    is_active: true,
    created_at: '2026-01-01T00:00:00Z',
  };
  return {
    access_token: `mock-access-${role}`,
    refresh_token: `mock-refresh-${role}`,
    token_type: 'bearer',
    user,
  };
}

export function mockRegister(fullName: string, email: string, password: string): AuthTokens {
  if (fullName.trim().length < 2) throw new Error('Enter your full name.');
  if (!email.includes('@')) throw new Error('Enter a valid email address.');
  if (password.length < 8) throw new Error('Password must be at least 8 characters.');
  const user = {
    id: 100,
    full_name: fullName.trim(),
    email: email.trim().toLowerCase(),
    phone: null,
    role: 'CITIZEN' as const,
    ward_id: null,
    department_id: null,
    is_active: true,
    created_at: '2026-01-01T00:00:00Z',
  };
  return { access_token: 'mock-access-CITIZEN', refresh_token: 'mock-refresh-CITIZEN', token_type: 'bearer', user };
}
