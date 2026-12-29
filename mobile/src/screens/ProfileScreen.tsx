import { StyleSheet, Text, View } from 'react-native';

import { useAuth } from '../auth/AuthContext';
import { AppButton } from '../components/AppButton';
import { colors, spacing } from '../theme/theme';

export function ProfileScreen() {
  const { user, logout } = useAuth();
  return (
    <View style={styles.container}>
      <Text style={styles.title}>Profile</Text>
      <View style={styles.card}>
        <Text style={styles.name}>{user?.full_name}</Text>
        <Text style={styles.detail}>{user?.email}</Text>
        <Text style={styles.detail}>Role: {user?.role}</Text>
        {user?.phone ? <Text style={styles.detail}>{user.phone}</Text> : null}
      </View>
      <AppButton label="Sign out" onPress={() => void logout()} tone="danger" />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background, padding: spacing.lg },
  title: { color: colors.primary, fontSize: 24, fontWeight: '800', marginBottom: spacing.lg },
  card: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.lg, marginBottom: spacing.lg },
  name: { color: colors.text, fontSize: 18, fontWeight: '800', marginBottom: spacing.sm },
  detail: { color: colors.muted, marginBottom: spacing.xs },
});
