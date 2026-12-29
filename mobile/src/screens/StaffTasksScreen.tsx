import { ActivityIndicator, FlatList, Pressable, StyleSheet, Text, View } from 'react-native';

import { AppButton } from '../components/AppButton';
import { useStaffTasks } from '../hooks/useReports';
import { colors, spacing } from '../theme/theme';
import { ReportSummary } from '../types/reports';

export function StaffTasksScreen({ onOpenTask }: { onOpenTask: (report: ReportSummary) => void }) {
  const taskQuery = useStaffTasks();
  return (
    <View style={styles.container}>
      <Text style={styles.title}>My assigned tasks</Text>
      {taskQuery.isPending ? <ActivityIndicator color={colors.primary} /> : null}
      {taskQuery.isError ? (
        <View style={styles.state}><Text style={styles.error}>Could not load tasks.</Text><AppButton label="Retry" onPress={() => taskQuery.refetch()} /></View>
      ) : null}
      {!taskQuery.isPending && !taskQuery.isError && taskQuery.data.items.length === 0 ? <View style={styles.state}><Text style={styles.muted}>No tasks assigned.</Text></View> : null}
      <FlatList
        data={taskQuery.data?.items ?? []}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={{ gap: spacing.sm }}
        renderItem={({ item }) => (
          <Pressable accessibilityRole="button" onPress={() => onOpenTask(item)} style={styles.card}>
            <Text style={styles.ref}>{item.ref_code}</Text>
            <Text style={styles.cardTitle}>{item.title}</Text>
            <Text style={styles.status}>{item.status}</Text>
          </Pressable>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background, padding: spacing.lg },
  title: { color: colors.primary, fontSize: 24, fontWeight: '800', marginBottom: spacing.md },
  card: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.md },
  ref: { color: colors.muted },
  cardTitle: { color: colors.text, fontWeight: '700', marginVertical: spacing.xs },
  status: { color: colors.warning, fontWeight: '800' },
  state: { alignItems: 'center', padding: spacing.lg },
  muted: { color: colors.muted },
  error: { color: colors.danger, marginBottom: spacing.md },
});
