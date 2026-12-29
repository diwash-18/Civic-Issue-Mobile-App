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
import { CitizenHomeScreen } from '../screens/CitizenHomeScreen';
import { CitizenReportDetailScreen } from '../screens/CitizenReportDetailScreen';
import { MyReportsScreen } from '../screens/MyReportsScreen';
import { NewReportScreen } from '../screens/NewReportScreen';
import { OfficerQueueScreen } from '../screens/OfficerQueueScreen';
import { OfficerDetailScreen } from '../screens/OfficerDetailScreen';
import { OfficerMapScreen } from '../screens/OfficerMapScreen';
import { StaffTasksScreen } from '../screens/StaffTasksScreen';
import { StaffTaskDetailScreen } from '../screens/StaffTaskDetailScreen';
import { NotificationsScreen } from '../screens/NotificationsScreen';
import { AdminScreen } from '../screens/AdminScreen';
import { colors } from '../theme/theme';

const AuthStack = createNativeStackNavigator();
const MainTabs = createBottomTabNavigator();
const CitizenStack = createNativeStackNavigator();
const ReportsStack = createNativeStackNavigator();
const OfficerStack = createNativeStackNavigator();
const StaffStack = createNativeStackNavigator();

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
  if (user?.role === 'CITIZEN') {
    return (
      <MainTabs.Navigator screenOptions={{
        headerStyle: { backgroundColor: colors.primary },
        headerTintColor: '#FFFFFF',
        tabBarActiveTintColor: colors.primary,
        tabBarInactiveTintColor: colors.muted,
      }}>
        <MainTabs.Screen name="Home">
          {() => (
            <CitizenStack.Navigator screenOptions={{ headerShown: false }}>
              <CitizenStack.Screen name="CitizenHome">
                {({ navigation }: any) => <CitizenHomeScreen onOpenReport={(report) => navigation.navigate('CitizenDetail', { reportId: report.id })} onCreate={() => navigation.getParent()?.navigate('Report')} />}
              </CitizenStack.Screen>
              <CitizenStack.Screen name="CitizenDetail">
                {({ route, navigation }: any) => <CitizenReportDetailScreen reportId={route.params.reportId} onBack={() => navigation.goBack()} />}
              </CitizenStack.Screen>
            </CitizenStack.Navigator>
          )}
        </MainTabs.Screen>
        <MainTabs.Screen name="MyReports">
          {() => (
            <ReportsStack.Navigator screenOptions={{ headerShown: false }}>
              <ReportsStack.Screen name="MyReportsList">
                {({ navigation }: any) => <MyReportsScreen onOpenReport={(report) => navigation.navigate('MyReportDetail', { reportId: report.id })} onCreate={() => navigation.getParent()?.navigate('Report')} />}
              </ReportsStack.Screen>
              <ReportsStack.Screen name="MyReportDetail">
                {({ route, navigation }: any) => <CitizenReportDetailScreen reportId={route.params.reportId} onBack={() => navigation.goBack()} />}
              </ReportsStack.Screen>
            </ReportsStack.Navigator>
          )}
        </MainTabs.Screen>
        <MainTabs.Screen name="Report">
          {() => <NewReportScreen onCreated={(refCode) => undefined} />}
        </MainTabs.Screen>
        <MainTabs.Screen name="Alerts" component={NotificationsScreen} />
        <MainTabs.Screen name="Profile" component={ProfileScreen} />
      </MainTabs.Navigator>
    );
  }
  if (user?.role === 'OFFICER') {
    return (
      <MainTabs.Navigator
        screenOptions={{
          headerStyle: { backgroundColor: colors.primary },
          headerTintColor: '#FFFFFF',
          tabBarActiveTintColor: colors.primary,
          tabBarInactiveTintColor: colors.muted,
        }}
      >
        <MainTabs.Screen name="Dashboard" component={RoleHomeScreen} options={{ title: 'Dashboard' }} />
        <MainTabs.Screen name="Queue">
          {() => (
            <OfficerStack.Navigator screenOptions={{ headerShown: false }}>
              <OfficerStack.Screen name="OfficerQueue">
                {({ navigation }: any) => <OfficerQueueScreen onOpenReport={(report) => navigation.navigate('OfficerDetail', { reportId: report.id })} onMap={() => navigation.getParent()?.navigate('Map')} />}
              </OfficerStack.Screen>
              <OfficerStack.Screen name="OfficerDetail">
                {({ route, navigation }: any) => <OfficerDetailScreen reportId={route.params.reportId} onBack={() => navigation.goBack()} />}
              </OfficerStack.Screen>
            </OfficerStack.Navigator>
          )}
        </MainTabs.Screen>
        <MainTabs.Screen name="Map" component={OfficerMapScreen} />
        <MainTabs.Screen name="Alerts" component={NotificationsScreen} />
        <MainTabs.Screen name="Profile" component={ProfileScreen} />
      </MainTabs.Navigator>
    );
  }
  if (user?.role === 'STAFF') {
    return (
      <MainTabs.Navigator
        screenOptions={{
          headerStyle: { backgroundColor: colors.primary },
          headerTintColor: '#FFFFFF',
          tabBarActiveTintColor: colors.primary,
          tabBarInactiveTintColor: colors.muted,
        }}
      >
        <MainTabs.Screen name="Tasks">
          {() => (
            <StaffStack.Navigator screenOptions={{ headerShown: false }}>
              <StaffStack.Screen name="TaskList">
                {({ navigation }: any) => <StaffTasksScreen onOpenTask={(report) => navigation.navigate('TaskDetail', { reportId: report.id })} />}
              </StaffStack.Screen>
              <StaffStack.Screen name="TaskDetail">
                {({ route, navigation }: any) => <StaffTaskDetailScreen reportId={route.params.reportId} onBack={() => navigation.goBack()} />}
              </StaffStack.Screen>
            </StaffStack.Navigator>
          )}
        </MainTabs.Screen>
        <MainTabs.Screen name="History" component={RoleHomeScreen} options={{ title: 'History' }} />
        <MainTabs.Screen name="Alerts" component={NotificationsScreen} />
        <MainTabs.Screen name="Profile" component={ProfileScreen} />
      </MainTabs.Navigator>
    );
  }
  if (user?.role === 'ADMIN') {
    return (
      <MainTabs.Navigator
        screenOptions={{
          headerStyle: { backgroundColor: colors.primary },
          headerTintColor: '#FFFFFF',
          tabBarActiveTintColor: colors.primary,
          tabBarInactiveTintColor: colors.muted,
        }}
      >
        <MainTabs.Screen name="Users" component={AdminScreen} options={{ title: 'Users' }} />
        <MainTabs.Screen name="Departments" component={AdminScreen} options={{ title: 'Departments' }} />
        <MainTabs.Screen name="Wards" component={AdminScreen} options={{ title: 'Wards' }} />
        <MainTabs.Screen name="Categories" component={AdminScreen} options={{ title: 'Categories' }} />
        <MainTabs.Screen name="Profile" component={ProfileScreen} />
      </MainTabs.Navigator>
    );
  }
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
