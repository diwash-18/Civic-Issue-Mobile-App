import { StyleSheet, Text, View } from 'react-native';

import { useAuth } from '../auth/AuthContext';
import { colors, spacing } from '../theme/theme';

export function RoleHomeScreen() {
  const { user } = useAuth();
  const roleText = {
    CITIZEN: 'Citizen reporting',
    OFFICER: 'Officer queue',
    STAFF: 'Department staff tasks',
    ADMIN: 'Administration',
  }[user?.role ?? 'CITIZEN'];

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Sample data preview</Text>
      <Text style={styles.subtitle}>{roleText}</Text>
      <View style={styles.notice}>
        <Text style={styles.noticeTitle}>Chandragiri Municipality</Text>
        <Text style={styles.noticeText}>Kathmandu, Nepal - clearly fictional academic sample data.</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background, padding: spacing.lg },
  title: { color: colors.primary, fontSize: 24, fontWeight: '800', marginBottom: spacing.xs },
  subtitle: { color: colors.text, fontSize: 18, marginBottom: spacing.lg },
  notice: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.lg },
  noticeTitle: { color: colors.primary, fontWeight: '800', marginBottom: spacing.xs },
  noticeText: { color: colors.muted, lineHeight: 22 },
});
