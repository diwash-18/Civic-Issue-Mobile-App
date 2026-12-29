import axios, { AxiosError, AxiosRequestConfig } from 'axios';
import * as SecureStore from 'expo-secure-store';

const ACCESS_KEY = 'civic_access_token';
const REFRESH_KEY = 'civic_refresh_token';

export const api = axios.create({
  baseURL: process.env.EXPO_PUBLIC_API_URL ?? 'http://127.0.0.1:8000/api/v1',
  timeout: 10_000,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use(async (config) => {
  const accessToken = await SecureStore.getItemAsync(ACCESS_KEY);
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`;
  return config;
});

let refreshing: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  if (!refreshing) {
    refreshing = (async () => {
      const refreshToken = await SecureStore.getItemAsync(REFRESH_KEY);
      if (!refreshToken) return null;
      try {
        const response = await axios.post(
          `${process.env.EXPO_PUBLIC_API_URL ?? 'http://127.0.0.1:8000/api/v1'}/auth/refresh`,
          { refresh_token: refreshToken },
          { timeout: 10_000 },
        );
        await SecureStore.setItemAsync(ACCESS_KEY, response.data.access_token);
        await SecureStore.setItemAsync(REFRESH_KEY, response.data.refresh_token);
        return response.data.access_token as string;
      } catch {
        await Promise.all([
          SecureStore.deleteItemAsync(ACCESS_KEY),
          SecureStore.deleteItemAsync(REFRESH_KEY),
        ]);
        return null;
      } finally {
        refreshing = null;
      }
    })();
  }
  return refreshing;
}

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as AxiosRequestConfig & { _retry?: boolean };
    if (error.response?.status === 401 && original && !original._retry && !original.url?.includes('/auth/login') && !original.url?.includes('/auth/refresh')) {
      original._retry = true;
      const accessToken = await refreshAccessToken();
      if (accessToken) {
        original.headers = { ...original.headers, Authorization: `Bearer ${accessToken}` };
        return api.request(original);
      }
    }
    throw error;
  },
);
