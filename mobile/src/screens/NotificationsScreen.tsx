import { useEffect, useState } from 'react';
import { ActivityIndicator, FlatList, Pressable, StyleSheet, Text, View } from 'react-native';

import { reportService } from '../api/reportService';
import { AppButton } from '../components/AppButton';
import { colors, spacing } from '../theme/theme';
import { NotificationList } from '../types/reports';

export function NotificationsScreen() {
  const [data, setData] = useState<NotificationList | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true); setError('');
    try { setData(await reportService.notifications()); }
    catch { setError('Could not load notifications.'); }
    finally { setLoading(false); }
  };

  useEffect(() => { void load(); }, []);

  if (loading) return <View style={styles.center}><ActivityIndicator color={colors.primary} /></View>;
  if (error) return <View style={styles.center}><Text style={styles.error}>{error}</Text><AppButton label="Retry" onPress={() => void load()} /></View>;

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Notifications</Text>
      <Text style={styles.unread}>{data?.unread_count ?? 0} unread</Text>
      {data?.items.length === 0 ? <Text style={styles.muted}>No notifications.</Text> : null}
      <FlatList
        data={data?.items ?? []}
        keyExtractor={(item) => String(item.id)}
        renderItem={({ item }) => (
          <Pressable accessibilityRole="button" onPress={async () => {
            if (!item.is_read) { await reportService.markNotificationRead(item.id); await load(); }
          }} style={[styles.card, item.is_read ? null : styles.unreadCard]}>
            <Text style={styles.message}>{item.message}</Text>
            <Text style={styles.status}>{item.is_read ? 'Read' : 'Unread'}</Text>
          </Pressable>
        )}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background, padding: spacing.lg },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.background },
  title: { color: colors.primary, fontSize: 24, fontWeight: '800' },
  unread: { color: colors.warning, fontWeight: '700', marginVertical: spacing.sm },
  card: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.md, marginBottom: spacing.sm },
  unreadCard: { borderColor: colors.primary },
  message: { color: colors.text },
  status: { color: colors.muted, marginTop: spacing.xs },
  muted: { color: colors.muted, marginTop: spacing.lg },
  error: { color: colors.danger, marginBottom: spacing.md },
});
