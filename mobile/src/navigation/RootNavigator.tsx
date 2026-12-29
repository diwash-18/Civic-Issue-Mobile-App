import { useState } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';

import { useAuth } from '../auth/AuthContext';
import { LoginScreen } from '../screens/LoginScreen';
import { ProfileScreen } from '../screens/ProfileScreen';
import { RegisterScreen } from '../screens/RegisterScreen';
import { RoleHomeScreen } from '../screens/RoleHomeScreen';
import { SplashScreen } from '../screens/SplashScreen';
import { colors } from '../theme/theme';

const AuthStack = createNativeStackNavigator();
const MainTabs = createBottomTabNavigator();

function AuthNavigator() {
  const [screen, setScreen] = useState<'login' | 'register'>('login');
  return (
    <AuthStack.Navigator screenOptions={{ headerShown: false }}>
      {screen === 'login' ? (
        <AuthStack.Screen name="Login">
          {() => <LoginScreen onRegister={() => setScreen('register')} />}
        </AuthStack.Screen>
      ) : (
        <AuthStack.Screen name="Register">
          {() => <RegisterScreen onLogin={() => setScreen('login')} />}
        </AuthStack.Screen>
      )}
    </AuthStack.Navigator>
  );
}

function MainNavigator() {
  const { user } = useAuth();
  return (
    <MainTabs.Navigator
      screenOptions={{
        headerStyle: { backgroundColor: colors.primary },
        headerTintColor: '#FFFFFF',
        tabBarActiveTintColor: colors.primary,
        tabBarInactiveTintColor: colors.muted,
        tabBarLabelStyle: { fontWeight: '700' },
      }}
    >
      <MainTabs.Screen name={user?.role ?? 'Role'} component={RoleHomeScreen} options={{ title: 'Home' }} />
      <MainTabs.Screen name="Profile" component={ProfileScreen} />
    </MainTabs.Navigator>
  );
}

export function RootNavigator() {
  const { user, isLoading } = useAuth();
  if (isLoading) return <SplashScreen />;
  return (
    <NavigationContainer>
      {user ? <MainNavigator /> : <AuthNavigator />}
    </NavigationContainer>
  );
}
