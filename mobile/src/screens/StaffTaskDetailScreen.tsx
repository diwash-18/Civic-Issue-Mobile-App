import { useState } from 'react';
import { ActivityIndicator, ScrollView, StyleSheet, Text, View } from 'react-native';
import * as ImagePicker from 'expo-image-picker';

import { AppButton } from '../components/AppButton';
import { FormField } from '../components/FormField';
import { reportService } from '../api/reportService';
import { useReportDetail } from '../hooks/useReports';
import { colors, spacing } from '../theme/theme';

export function StaffTaskDetailScreen({ reportId, onBack }: { reportId: number; onBack: () => void }) {
  const query = useReportDetail(reportId);
  const [remark, setRemark] = useState('');
  const [proof, setProof] = useState<{ uri: string; mimeType: string } | null>(null);
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);

  const run = async (action: () => Promise<unknown>) => {
    setBusy(true); setMessage('');
    try { await action(); await query.refetch(); }
    catch (error) { setMessage(error instanceof Error ? error.message : 'The action failed.'); }
    finally { setBusy(false); }
  };

  const chooseProof = async () => {
    const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permission.granted) { setMessage('Photo permission was denied.'); return; }
    const result = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.8 });
    if (!result.canceled) setProof({ uri: result.assets[0].uri, mimeType: result.assets[0].mimeType ?? 'image/jpeg' });
  };

  if (query.isPending) return <View style={styles.center}><ActivityIndicator color={colors.primary} /></View>;
  if (query.isError) return <View style={styles.center}><Text style={styles.error}>Could not load task.</Text><AppButton label="Retry" onPress={() => query.refetch()} /></View>;
  const report = query.data;
  if (!report) return null;

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ padding: spacing.lg }}>
      <AppButton label="Back" onPress={onBack} />
      <View style={styles.card}>
        <Text style={styles.ref}>{report.ref_code}</Text>
        <Text style={styles.title}>{report.title}</Text>
        <Text style={styles.status}>{report.status}</Text>
        <Text style={styles.description}>{report.description}</Text>
      </View>
      <FormField label="Progress remark / hold reason" value={remark} onChangeText={setRemark} multiline numberOfLines={4} />
      {report.status === 'ASSIGNED' ? <AppButton label="Start work" loading={busy} onPress={() => run(() => reportService.staffStatus(report.id, 'IN_PROGRESS', remark || 'Work started'))} /> : null}
      {report.status === 'IN_PROGRESS' ? (
        <>
          <AppButton label="Put on hold" tone="danger" loading={busy} disabled={!remark.trim()} onPress={() => run(() => reportService.staffStatus(report.id, 'ON_HOLD', remark))} />
          <View style={{ height: spacing.sm }} />
        </>
      ) : null}
      {report.status === 'ON_HOLD' ? <AppButton label="Resume work" loading={busy} onPress={() => run(() => reportService.staffStatus(report.id, 'IN_PROGRESS', remark || 'Work resumed'))} /> : null}
      {report.status === 'IN_PROGRESS' ? (
        <>
          <AppButton label={proof ? 'Proof selected' : 'Choose AFTER proof photo'} onPress={() => void chooseProof()} />
          <View style={{ height: spacing.sm }} />
          {proof ? <AppButton label="Upload proof" loading={busy} onPress={() => run(async () => { await reportService.staffProof(report.id, proof.uri, proof.mimeType); setProof(null); })} /> : null}
          <View style={{ height: spacing.sm }} />
          <AppButton label="Resolve with remark" loading={busy} disabled={!remark.trim()} onPress={() => run(() => reportService.staffStatus(report.id, 'RESOLVED', remark))} />
        </>
      ) : null}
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
  error: { color: colors.danger, marginVertical: spacing.md },
});
