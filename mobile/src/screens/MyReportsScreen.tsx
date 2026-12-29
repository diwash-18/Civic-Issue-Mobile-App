import { ActivityIndicator, FlatList, Pressable, StyleSheet, Text, View } from 'react-native';

import { AppButton } from '../components/AppButton';
import { useReports } from '../hooks/useReports';
import { colors, spacing } from '../theme/theme';
import { ReportSummary } from '../types/reports';

export function MyReportsScreen({ onOpenReport, onCreate }: { onOpenReport: (report: ReportSummary) => void; onCreate: () => void }) {
  const query = useReports();
  if (query.isPending) return <View style={styles.center}><ActivityIndicator color={colors.primary} /></View>;
  if (query.isError) return <View style={styles.center}><Text style={styles.error}>Could not load your reports.</Text><AppButton label="Retry" onPress={() => query.refetch()} /></View>;
  if (query.data.items.length === 0) return (
    <View style={styles.center}>
      <Text style={styles.empty}>You have not submitted a report yet.</Text>
      <AppButton label="Report an Issue" onPress={onCreate} />
    </View>
  );
  return (
    <FlatList
      style={styles.container}
      contentContainerStyle={{ padding: spacing.lg, gap: spacing.sm }}
      data={query.data.items}
      keyExtractor={(item) => String(item.id)}
      renderItem={({ item }) => (
        <Pressable accessibilityRole="button" onPress={() => onOpenReport(item)} style={styles.card}>
          <Text style={styles.ref}>{item.ref_code}</Text>
          <Text style={styles.title}>{item.title}</Text>
          <Text style={styles.status}>{item.status}</Text>
        </Pressable>
      )}
    />
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.background, padding: spacing.lg },
  card: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.md },
  ref: { color: colors.muted },
  title: { color: colors.text, fontWeight: '700', marginVertical: spacing.xs },
  status: { color: colors.warning, fontWeight: '800' },
  empty: { color: colors.muted, marginBottom: spacing.md },
  error: { color: colors.danger, marginBottom: spacing.md },
});
