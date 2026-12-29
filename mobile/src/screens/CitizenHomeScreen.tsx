import { useState } from 'react';
import { ActivityIndicator, FlatList, Pressable, StyleSheet, Text, View } from 'react-native';

import { AppButton } from '../components/AppButton';
import { FormField } from '../components/FormField';
import { useReports } from '../hooks/useReports';
import { colors, spacing } from '../theme/theme';
import { ReportSummary } from '../types/reports';

interface Props {
  onOpenReport: (report: ReportSummary) => void;
  onCreate: () => void;
}

export function CitizenHomeScreen({ onOpenReport, onCreate }: Props) {
  const [search, setSearch] = useState('');
  const query = useReports({ search });
  return (
    <View style={styles.container}>
      <Text style={styles.title}>Chandragiri Municipality</Text>
      <Text style={styles.subtitle}>Fictional academic sample reports</Text>
      <AppButton label="+ Report an Issue" onPress={onCreate} />
      <FormField label="Search reports" value={search} onChangeText={setSearch} placeholder="Reference, title or description" />
      {query.isPending ? <ActivityIndicator color={colors.primary} /> : null}
      {query.isError ? (
        <View style={styles.state}>
          <Text style={styles.stateText}>Could not load reports.</Text>
          <AppButton label="Retry" onPress={() => query.refetch()} />
        </View>
      ) : null}
      {!query.isPending && !query.isError && query.data?.items.length === 0 ? (
        <View style={styles.state}><Text style={styles.stateText}>No reports found.</Text></View>
      ) : null}
      <FlatList
        data={query.data?.items ?? []}
        keyExtractor={(item) => String(item.id)}
        contentContainerStyle={{ gap: spacing.sm }}
        renderItem={({ item }) => (
          <Pressable accessibilityRole="button" onPress={() => onOpenReport(item)} style={styles.card}>
            <Text style={styles.ref}>{item.ref_code}</Text>
            <Text style={styles.cardTitle}>{item.title}</Text>
            <Text style={[styles.status, item.status === 'RESOLVED' ? styles.success : null]}>{item.status}</Text>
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
  card: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.md },
  ref: { color: colors.muted, fontSize: 12 },
  cardTitle: { color: colors.text, fontWeight: '700', marginVertical: spacing.xs },
  status: { color: colors.warning, fontWeight: '800' },
  success: { color: colors.success },
  state: { alignItems: 'center', padding: spacing.lg },
  stateText: { color: colors.muted, marginBottom: spacing.sm },
});
