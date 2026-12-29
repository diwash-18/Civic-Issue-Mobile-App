import { ActivityIndicator, FlatList, Pressable, StyleSheet, Text, View } from 'react-native';

import { AppButton } from '../components/AppButton';
import { useReports } from '../hooks/useReports';
import { colors, spacing } from '../theme/theme';
import { ReportSummary } from '../types/reports';

export function OfficerQueueScreen({ onOpenReport, onMap }: { onOpenReport: (report: ReportSummary) => void; onMap: () => void }) {
  const query = useReports();
  return (
    <View style={styles.container}>
      <Text style={styles.title}>Officer queue</Text>
      <Text style={styles.subtitle}>Own ward / sample data</Text>
      <AppButton label="View report map" onPress={onMap} />
      {query.isPending ? <ActivityIndicator color={colors.primary} style={{ marginTop: spacing.lg }} /> : null}
      {query.isError ? (
        <View style={styles.state}>
          <Text style={styles.error}>Could not load the queue.</Text>
          <AppButton label="Retry" onPress={() => query.refetch()} />
        </View>
      ) : null}
      {!query.isPending && !query.isError && query.data.items.length === 0 ? <View style={styles.state}><Text style={styles.muted}>No reports in the queue.</Text></View> : null}
      <FlatList
        data={query.data?.items ?? []}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={{ gap: spacing.sm, paddingTop: spacing.md }}
        renderItem={({ item }) => (
          <Pressable accessibilityRole="button" onPress={() => onOpenReport(item)} style={styles.card}>
            <Text style={styles.ref}>{item.ref_code}</Text>
            <Text style={styles.cardTitle}>{item.title}</Text>
            <Text style={styles.status}>{item.status} · {item.priority ?? 'No priority'}</Text>
          </Pressable>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background, padding: spacing.lg },
  title: { color: colors.primary, fontSize: 24, fontWeight: '800' },
  subtitle: { color: colors.muted, marginBottom: spacing.md },
  card: { backgroundColor: colors.surface, borderWidth: 1, borderColor: colors.border, borderRadius: 12, padding: spacing.md },
  ref: { color: colors.muted },
  cardTitle: { color: colors.text, fontWeight: '700', marginVertical: spacing.xs },
  status: { color: colors.warning, fontWeight: '800' },
  state: { alignItems: 'center', padding: spacing.lg },
  muted: { color: colors.muted },
  error: { color: colors.danger, marginBottom: spacing.md },
});
