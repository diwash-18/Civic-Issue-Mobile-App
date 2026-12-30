import { useEffect, useState } from 'react';
import { ActivityIndicator, ScrollView, StyleSheet, Text, View } from 'react-native';

import { useAuth } from '../auth/AuthContext';
import { reportService } from '../api/reportService';
import { DashboardResponse } from '../types/reports';
import { colors, spacing } from '../theme/theme';
import { AppButton } from '../components/AppButton';

export function RoleHomeScreen() {
  const { user } = useAuth();
  const roleText = {
    CITIZEN: 'Citizen reporting',
    OFFICER: 'Officer queue',
    STAFF: 'Department staff tasks',
    ADMIN: 'Administration',
  }[user?.role ?? 'CITIZEN'];
  const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      setDashboard(await reportService.dashboard());
    } catch {
      setError('Could not load dashboard data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { if (user?.role === 'OFFICER' || user?.role === 'ADMIN') void load(); else setLoading(false); }, [user?.role]);

  if (loading) return <View style={styles.center}><ActivityIndicator color={colors.primary} /></View>;
  if (error) return <View style={styles.center}><Text style={styles.error}>{error}</Text><AppButton label="Retry" onPress={() => void load()} /></View>;

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ padding: spacing.lg }}>
      <Text style={styles.title}>Sample data preview</Text>
      <Text style={styles.subtitle}>{roleText}</Text>
      <View style={styles.notice}>
        <Text style={styles.noticeTitle}>Chandragiri Municipality</Text>
        <Text style={styles.noticeText}>Kathmandu, Nepal - clearly fictional academic sample data.</Text>
      </View>
      {dashboard ? (
        <View style={styles.dashboard}>
          <Text style={styles.section}>Municipal overview</Text>
          <View style={styles.cards}>
            <View style={styles.card}><Text style={styles.metric}>{dashboard.summary.total_reports}</Text><Text style={styles.label}>Total reports</Text></View>
            <View style={styles.card}><Text style={styles.metric}>{dashboard.summary.resolution_rate}%</Text><Text style={styles.label}>Resolution rate</Text></View>
            <View style={styles.card}><Text style={styles.metric}>{dashboard.summary.overdue_count}</Text><Text style={styles.label}>Overdue</Text></View>
            <View style={styles.card}><Text style={styles.metric}>{dashboard.three_month_forecast}</Text><Text style={styles.label}>Next-month forecast</Text></View>
          </View>
          <Text style={styles.section}>Monthly report trend</Text>
          {dashboard.monthly_trend.length === 0 ? <Text style={styles.empty}>No trend data.</Text> : dashboard.monthly_trend.slice(-6).map((item) => (
            <View key={item.label} style={styles.trendRow}>
              <Text style={styles.trendLabel}>{item.label}</Text>
              <View style={[styles.trendBar, { width: `${Math.min(100, item.count)}%` }]} />
              <Text style={styles.trendCount}>{item.count}</Text>
            </View>
          ))}
          <Text style={styles.section}>Category breakdown</Text>
          {dashboard.by_category.map((item) => (
            <View key={item.label} style={styles.breakdownRow}><Text style={styles.breakdownLabel}>{item.label}</Text><Text style={styles.breakdownCount}>{item.count}</Text></View>
          ))}
        </View>
      ) : (
        <Text style={styles.empty}>Dashboard analytics are available to officers and administrators.</Text>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background, padding: spacing.lg },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.background, padding: spacing.lg },
  title: { color: colors.primary, fontSize: 24, fontWeight: '800', marginBottom: spacing.xs },
  subtitle: { color: colors.text, fontSize: 18, marginBottom: spacing.lg },
  notice: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.lg },
  noticeTitle: { color: colors.primary, fontWeight: '800', marginBottom: spacing.xs },
  noticeText: { color: colors.muted, lineHeight: 22 },
  error: { color: colors.danger, marginBottom: spacing.md, textAlign: 'center' },
  empty: { color: colors.muted, marginVertical: spacing.md },
  dashboard: { marginTop: spacing.lg },
  section: { color: colors.primary, fontSize: 18, fontWeight: '800', marginVertical: spacing.md },
  cards: { flexDirection: 'row', flexWrap: 'wrap', gap: spacing.sm },
  card: { width: '48%', backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.md },
  metric: { color: colors.primary, fontSize: 22, fontWeight: '900' },
  label: { color: colors.muted, marginTop: spacing.xs },
  trendRow: { height: 34, flexDirection: 'row', alignItems: 'center', marginBottom: spacing.sm },
  trendLabel: { width: 62, color: colors.text, fontSize: 12 },
  trendBar: { height: 12, maxWidth: '65%', minWidth: 4, backgroundColor: colors.primary, borderRadius: 6, marginHorizontal: spacing.sm },
  trendCount: { color: colors.text, fontWeight: '700' },
  breakdownRow: { flexDirection: 'row', justifyContent: 'space-between', backgroundColor: colors.surface, borderBottomWidth: 1, borderBottomColor: colors.border, paddingVertical: spacing.sm },
  breakdownLabel: { color: colors.text, flex: 1 },
  breakdownCount: { color: colors.primary, fontWeight: '800' },
});
