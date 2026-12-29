import { useState } from 'react';
import { ActivityIndicator, ScrollView, StyleSheet, Text, View } from 'react-native';

import { AppButton } from '../components/AppButton';
import { FormField } from '../components/FormField';
import { reportService } from '../api/reportService';
import { useReportDetail } from '../hooks/useReports';
import { colors, spacing } from '../theme/theme';

export function CitizenReportDetailScreen({ reportId, onBack }: { reportId: number; onBack: () => void }) {
  const query = useReportDetail(reportId);
  const [reply, setReply] = useState('');
  const [rating, setRating] = useState('');
  const [comment, setComment] = useState('');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);

  const run = async (action: () => Promise<unknown>) => {
    setBusy(true); setMessage('');
    try { await action(); await query.refetch(); }
    catch (error) { setMessage(error instanceof Error ? error.message : 'The action failed.'); }
    finally { setBusy(false); }
  };

  if (query.isPending) return <View style={styles.center}><ActivityIndicator color={colors.primary} /></View>;
  if (query.isError) return <View style={styles.center}><Text style={styles.error}>Could not load report.</Text><AppButton label="Retry" onPress={() => query.refetch()} /></View>;
  const report = query.data;
  if (!report) return <View style={styles.center}><Text>No report found.</Text></View>;

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ padding: spacing.lg }}>
      <AppButton label="Back" onPress={onBack} tone="primary" />
      <View style={styles.card}>
        <Text style={styles.ref}>{report.ref_code}</Text>
        <Text style={styles.title}>{report.title}</Text>
        <Text style={styles.status}>{report.status}</Text>
        <Text style={styles.description}>{report.description}</Text>
      </View>
      <Text style={styles.section}>Status timeline</Text>
      {report.history.length === 0 ? <Text style={styles.muted}>No status history yet.</Text> : report.history.map((item) => (
        <View key={item.id} style={styles.history}>
          <Text style={styles.historyStatus}>{item.old_status} → {item.new_status}</Text>
          {item.remark ? <Text style={styles.muted}>{item.remark}</Text> : null}
        </View>
      ))}
      {report.status === 'NEEDS_INFORMATION' ? (
        <View style={styles.card}>
          <Text style={styles.section}>Reply to information request</Text>
          <FormField label="Your reply" value={reply} onChangeText={setReply} multiline numberOfLines={4} />
          <AppButton label="Send reply" loading={busy} disabled={!reply.trim()} onPress={() => run(async () => { await reportService.reply(report.id, reply); setReply(''); })} />
        </View>
      ) : null}
      {report.status === 'RESOLVED' ? (
        <View style={styles.card}>
          <AppButton label="Reopen report" tone="danger" loading={busy} onPress={() => run(() => reportService.reopen(report.id))} />
          <View style={{ height: spacing.md }} />
          <FormField label="Rating (1-5)" value={rating} onChangeText={setRating} keyboardType="number-pad" />
          <FormField label="Comment (optional)" value={comment} onChangeText={setComment} multiline numberOfLines={3} />
          <AppButton label="Submit feedback" loading={busy} disabled={!/^[1-5]$/.test(rating)} onPress={() => run(async () => { await reportService.feedback(report.id, Number(rating), comment); setRating(''); setComment(''); })} />
        </View>
      ) : null}
      {report.status !== 'CLOSED' && report.status !== 'REJECTED' ? (
        <AppButton label={report.supported_by_me ? 'Remove support' : 'Support this report'} loading={busy} onPress={() => run(() => reportService.support(report.id))} />
      ) : null}
      {message ? <Text style={styles.error}>{message}</Text> : null}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.background, padding: spacing.lg },
  card: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.md, marginVertical: spacing.md },
  ref: { color: colors.muted },
  title: { color: colors.text, fontSize: 20, fontWeight: '800', marginVertical: spacing.xs },
  status: { color: colors.warning, fontWeight: '800' },
  description: { color: colors.text, marginTop: spacing.sm, lineHeight: 22 },
  section: { color: colors.primary, fontSize: 17, fontWeight: '800', marginTop: spacing.md },
  history: { backgroundColor: colors.surface, borderRadius: 8, padding: spacing.md, marginTop: spacing.sm },
  historyStatus: { color: colors.text, fontWeight: '700' },
  muted: { color: colors.muted, marginTop: spacing.xs },
  error: { color: colors.danger, marginBottom: spacing.md },
});
