import * as SecureStore from 'expo-secure-store';

const ACCESS_KEY = 'civic_access_token';
const REFRESH_KEY = 'civic_refresh_token';
const USER_KEY = 'civic_user';

export async function saveSession(accessToken: string, refreshToken: string, userJson: string) {
  await Promise.all([
    SecureStore.setItemAsync(ACCESS_KEY, accessToken),
    SecureStore.setItemAsync(REFRESH_KEY, refreshToken),
    SecureStore.setItemAsync(USER_KEY, userJson),
  ]);
}

export async function getSession() {
  const [accessToken, refreshToken, userJson] = await Promise.all([
    SecureStore.getItemAsync(ACCESS_KEY),
    SecureStore.getItemAsync(REFRESH_KEY),
    SecureStore.getItemAsync(USER_KEY),
  ]);
  return { accessToken, refreshToken, userJson };
}

export async function clearSession() {
  await Promise.all([
    SecureStore.deleteItemAsync(ACCESS_KEY),
    SecureStore.deleteItemAsync(REFRESH_KEY),
    SecureStore.deleteItemAsync(USER_KEY),
  ]);
}
