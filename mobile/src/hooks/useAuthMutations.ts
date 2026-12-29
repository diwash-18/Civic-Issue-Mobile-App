import { useMutation } from '@tanstack/react-query';

import { useAuth } from '../auth/AuthContext';

export function useLoginMutation() {
  const { login } = useAuth();
  return useMutation({ mutationFn: ({ email, password }: { email: string; password: string }) => login(email, password) });
}

export function useRegisterMutation() {
  const { register } = useAuth();
  return useMutation({
    mutationFn: ({ fullName, email, phone, password }: { fullName: string; email: string; phone: string | null; password: string }) =>
      register(fullName, email, phone, password),
  });
}
