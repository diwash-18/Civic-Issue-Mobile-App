import { useEffect, useState } from 'react';
import { ActivityIndicator, ScrollView, StyleSheet, Text, View } from 'react-native';

import { AppButton } from '../components/AppButton';
import { FormField } from '../components/FormField';
import { reportService } from '../api/reportService';
import { useReportDetail } from '../hooks/useReports';
import { Department, DepartmentStaff, DuplicateCandidate } from '../types/reports';
import { colors, spacing } from '../theme/theme';

export function OfficerDetailScreen({ reportId, onBack }: { reportId: number; onBack: () => void }) {
  const query = useReportDetail(reportId);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [staff, setStaff] = useState<DepartmentStaff[]>([]);
  const [departmentId, setDepartmentId] = useState<number | null>(null);
  const [staffId, setStaffId] = useState<number | null>(null);
  const [remark, setRemark] = useState('');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const [duplicates, setDuplicates] = useState<DuplicateCandidate[]>([]);
  const [duplicatesLoading, setDuplicatesLoading] = useState(true);

  useEffect(() => { reportService.departments().then(setDepartments).catch(() => setMessage('Could not load departments.')); }, []);
  useEffect(() => {
    setDuplicatesLoading(true);
    reportService.reportDuplicates(reportId)
      .then(setDuplicates)
      .catch(() => setDuplicates([]))
      .finally(() => setDuplicatesLoading(false));
  }, [reportId]);
  useEffect(() => {
    setStaffId(null);
    if (departmentId) reportService.departmentStaff(departmentId).then(setStaff).catch(() => setStaff([]));
  }, [departmentId]);

  const run = async (action: () => Promise<unknown>) => {
    setBusy(true); setMessage('');
    try { await action(); await query.refetch(); }
    catch (error) { setMessage(error instanceof Error ? error.message : 'The action failed.'); }
    finally { setBusy(false); }
  };

  if (query.isPending) return <View style={styles.center}><ActivityIndicator color={colors.primary} /></View>;
  if (query.isError) return <View style={styles.center}><Text style={styles.error}>Could not load report.</Text><AppButton label="Retry" onPress={() => query.refetch()} /></View>;
  const report = query.data;
  if (!report) return null;

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ padding: spacing.lg }}>
      <AppButton label="Back" onPress={onBack} />
      <View style={styles.card}>
        <Text style={styles.ref}>{report.ref_code}</Text>
        <Text style={styles.title}>{report.title}</Text>
        <Text style={styles.status}>{report.status} · {report.priority ?? 'No priority'}</Text>
        <Text style={styles.description}>{report.description}</Text>
      </View>
      <Text style={styles.section}>Possible duplicates</Text>
      {duplicatesLoading ? <ActivityIndicator color={colors.primary} /> : null}
      {!duplicatesLoading && duplicates.length === 0 ? <Text style={styles.muted}>No likely duplicates found.</Text> : null}
      {duplicates.map((candidate) => (
        <View key={candidate.report_id} style={styles.card}>
          <Text style={styles.ref}>{candidate.ref_code}</Text>
          <Text style={styles.title}>{candidate.title}</Text>
          <Text style={styles.muted}>Similarity {(candidate.similarity * 100).toFixed(0)}% · {Math.round(candidate.distance_m)} m away</Text>
          <View style={styles.row}>
            <AppButton label="Confirm duplicate" tone="danger" loading={busy} onPress={() => run(() => reportService.decideDuplicate(report.id, candidate.report_id, 'CONFIRMED'))} />
            <AppButton label="Dismiss" loading={busy} onPress={() => run(() => reportService.decideDuplicate(report.id, candidate.report_id, 'DISMISSED'))} />
          </View>
        </View>
      ))}
      <Text style={styles.section}>Actions</Text>
      {report.status === 'SUBMITTED' ? <AppButton label="Verify report" loading={busy} onPress={() => run(() => reportService.changeStatus(report.id, 'UNDER_REVIEW', 'Officer verification'))} /> : null}
      {report.status === 'UNDER_REVIEW' || report.status === 'NEEDS_INFORMATION' ? (
        <>
          <AppButton label="Request information" loading={busy} onPress={() => run(() => reportService.changeStatus(report.id, 'NEEDS_INFORMATION', remark || 'Please provide more information'))} />
          <View style={{ height: spacing.sm }} />
          <AppButton label="Reject with reason" tone="danger" loading={busy} onPress={() => run(() => reportService.changeStatus(report.id, 'REJECTED', remark))} />
        </>
      ) : null}
      {report.status === 'RESOLVED' ? <AppButton label="Close report" loading={busy} onPress={() => run(() => reportService.changeStatus(report.id, 'CLOSED', 'Citizen/office confirmation'))} /> : null}
      <View style={{ height: spacing.md }} />
      <Text style={styles.section}>Priority</Text>
      <View style={styles.row}>
        {(['LOW', 'MEDIUM', 'HIGH'] as const).map((priority) => (
          <AppButton key={priority} label={priority} style={[styles.choice, report.priority === priority ? styles.choiceActive : null]} onPress={() => run(() => reportService.overridePriority(report.id, priority))} />
        ))}
      </View>
      <Text style={styles.section}>Assignment</Text>
      <Text style={styles.label}>Department</Text>
      <View style={styles.row}>
        {departments.map((department) => (
          <AppButton key={department.id} label={department.name} style={[styles.choice, departmentId === department.id ? styles.choiceActive : null]} onPress={() => setDepartmentId(department.id)} />
        ))}
      </View>
      {departmentId ? (
        <>
          <Text style={styles.label}>Department staff</Text>
          <View style={styles.row}>
            {staff.map((person) => (
              <AppButton key={person.id} label={person.full_name} style={[styles.choice, staffId === person.id ? styles.choiceActive : null]} onPress={() => setStaffId(person.id)} />
            ))}
          </View>
        </>
      ) : null}
      <FormField label="Remark / assignment note" value={remark} onChangeText={setRemark} multiline numberOfLines={3} />
      <AppButton label="Assign department" loading={busy} disabled={departmentId === null} onPress={() => {
        if (departmentId) void run(() => reportService.assign(report.id, departmentId, staffId, remark));
      }} />
      {message ? <Text style={styles.error}>{message}</Text> : null}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.background },
  card: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.md, marginVertical: spacing.md },
  ref: { color: colors.muted },
  title: { color: colors.text, fontSize: 20, fontWeight: '800', marginVertical: spacing.xs },
  status: { color: colors.warning, fontWeight: '800' },
  description: { color: colors.text, marginTop: spacing.sm, lineHeight: 22 },
  section: { color: colors.primary, fontSize: 17, fontWeight: '800', marginVertical: spacing.sm },
  label: { color: colors.text, fontWeight: '700', marginBottom: spacing.sm },
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: spacing.sm, marginBottom: spacing.md },
  choice: { minWidth: 96, backgroundColor: colors.muted },
  choiceActive: { backgroundColor: colors.primary },
  error: { color: colors.danger, marginVertical: spacing.md },
  muted: { color: colors.muted, marginBottom: spacing.sm },
});
