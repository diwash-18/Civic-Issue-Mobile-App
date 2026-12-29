import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { reportService } from '../api/reportService';

export function useWardsAndCategories() {
  return {
    wards: useQuery({ queryKey: ['wards'], queryFn: reportService.wards }),
    categories: useQuery({ queryKey: ['categories'], queryFn: reportService.categories }),
  };
}

export function useReports(params: { search?: string; status?: string; ward?: number; category?: number } = {}) {
  return useQuery({ queryKey: ['reports', params], queryFn: () => reportService.list({ ...params, page: 1, pageSize: 20 }) });
}

export function useReportDetail(id: number) {
  return useQuery({ queryKey: ['report', id], queryFn: () => reportService.detail(id), enabled: id > 0 });
}

export function useCreateReport() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: reportService.create,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['reports'] }),
  });
}

export function useStaffTasks() {
  return useQuery({
    queryKey: ['staffTasks'],
    queryFn: reportService.staffTasks,
  });
}
