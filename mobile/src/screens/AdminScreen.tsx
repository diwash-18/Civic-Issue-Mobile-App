import { useEffect, useState } from 'react';
import { ActivityIndicator, ScrollView, StyleSheet, Text, View } from 'react-native';

import { adminService } from '../api/adminService';
import { AppButton } from '../components/AppButton';
import { AdminCategory, AdminDepartment, AdminUser, AdminWard } from '../types/admin';
import { colors, spacing } from '../theme/theme';

export function AdminScreen() {
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [departments, setDepartments] = useState<AdminDepartment[]>([]);
  const [wards, setWards] = useState<AdminWard[]>([]);
  const [categories, setCategories] = useState<AdminCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const [nextUsers, nextDepartments, nextWards, nextCategories] = await Promise.all([
        adminService.users(),
        adminService.departments(),
        adminService.wards(),
        adminService.categories(),
      ]);
      setUsers(nextUsers);
      setDepartments(nextDepartments);
      setWards(nextWards);
      setCategories(nextCategories);
    } catch {
      setError('Could not load Admin management data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void load(); }, []);

  if (loading) return <View style={styles.center}><ActivityIndicator color={colors.primary} /></View>;
  if (error) return <View style={styles.center}><Text style={styles.error}>{error}</Text><AppButton label="Retry" onPress={() => void load()} /></View>;

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ padding: spacing.lg }}>
      <Text style={styles.title}>Administration</Text>
      {message ? <Text style={styles.success}>{message}</Text> : null}
      <Text style={styles.section}>Users ({users.length})</Text>
      {users.length === 0 ? <Text style={styles.muted}>No users found.</Text> : users.map((user) => (
        <View key={user.id} style={styles.card}>
          <Text style={styles.name}>{user.full_name}</Text>
          <Text style={styles.detail}>{user.email} · {user.role}</Text>
          <Text style={styles.detail}>{user.is_active ? 'Active' : 'Deactivated'}</Text>
          {user.is_active ? (
            <AppButton label="Deactivate" tone="danger" onPress={async () => {
              setMessage('');
              try {
                await adminService.deactivateUser(user.id);
                setMessage('User deactivated.');
                await load();
              } catch (error) {
                setMessage(error instanceof Error ? error.message : 'Could not deactivate user.');
              }
            }} />
          ) : null}
        </View>
      ))}
      <Text style={styles.section}>Departments ({departments.length})</Text>
      {departments.length === 0 ? <Text style={styles.muted}>No departments found.</Text> : departments.map((department) => (
        <View key={department.id} style={styles.card}>
          <Text style={styles.name}>{department.name}</Text>
          <Text style={styles.detail}>{department.contact ?? 'No contact'} · {department.is_active ? 'Active' : 'Inactive'}</Text>
        </View>
      ))}
      <Text style={styles.section}>Wards ({wards.length})</Text>
      {wards.length === 0 ? <Text style={styles.muted}>No wards found.</Text> : wards.map((ward) => (
        <View key={ward.id} style={styles.card}>
          <Text style={styles.name}>Ward {ward.ward_no} · {ward.name}</Text>
          <Text style={styles.detail}>{ward.municipality}</Text>
        </View>
      ))}
      <Text style={styles.section}>Categories ({categories.length})</Text>
      {categories.length === 0 ? <Text style={styles.muted}>No categories found.</Text> : categories.map((category) => (
        <View key={category.id} style={styles.card}>
          <Text style={styles.name}>{category.name}</Text>
          <Text style={styles.detail}>Severity {category.severity} · SLA {category.sla_hours ?? 'not set'} hours · {category.is_active ? 'Active' : 'Inactive'}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.background, padding: spacing.lg },
  title: { color: colors.primary, fontSize: 24, fontWeight: '800', marginBottom: spacing.md },
  section: { color: colors.primary, fontSize: 18, fontWeight: '800', marginTop: spacing.lg, marginBottom: spacing.sm },
  card: { backgroundColor: colors.surface, borderWidth: 1, borderColor: colors.border, borderRadius: 12, padding: spacing.md, marginBottom: spacing.sm },
  name: { color: colors.text, fontWeight: '800' },
  detail: { color: colors.muted, marginTop: spacing.xs },
  muted: { color: colors.muted },
  error: { color: colors.danger, marginBottom: spacing.md },
  success: { color: colors.success, fontWeight: '700' },
});
