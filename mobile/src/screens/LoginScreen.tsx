import { useState } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { useForm, Controller } from 'react-hook-form';

import { AppButton } from '../components/AppButton';
import { FormField } from '../components/FormField';
import { useLoginMutation } from '../hooks/useAuthMutations';
import { colors, spacing } from '../theme/theme';

interface Props { onRegister: () => void }

export function LoginScreen({ onRegister }: Props) {
  const [message, setMessage] = useState('');
  const login = useLoginMutation();
  const { control, handleSubmit } = useForm({ defaultValues: { email: '', password: '' } });

  const submit = handleSubmit(async (values) => {
    setMessage('');
    try {
      await login.mutateAsync(values);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Login failed.');
    }
  });

  return (
    <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
        <Text style={styles.title}>Sign in</Text>
        <Text style={styles.subtitle}>Civic Issue Reporting - sample academic prototype</Text>
        <Controller control={control} name="email" rules={{ required: 'Email is required' }} render={({ field, fieldState }) => (
          <FormField label="Email" value={field.value} onChangeText={field.onChange} autoCapitalize="none" keyboardType="email-address" error={fieldState.error?.message} />
        )} />
        <Controller control={control} name="password" rules={{ required: 'Password is required' }} render={({ field, fieldState }) => (
          <FormField label="Password" value={field.value} onChangeText={field.onChange} secureTextEntry error={fieldState.error?.message} />
        )} />
        {message ? <Text style={styles.error}>{message}</Text> : null}
        <AppButton label="Sign in" onPress={submit} loading={login.isPending} />
        <Pressable accessibilityRole="button" onPress={onRegister} style={styles.linkButton}>
          <Text style={styles.link}>Create a citizen account</Text>
        </Pressable>
        {process.env.EXPO_PUBLIC_USE_MOCKS === 'true' ? (
          <View style={styles.demo}>
            <Text style={styles.demoTitle}>Sample demo accounts</Text>
            <Text style={styles.demoText}>citizen1@example.com, officer@example.com, staff@example.com, admin@example.com</Text>
            <Text style={styles.demoText}>Use any non-empty password.</Text>
          </View>
        ) : null}
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { flexGrow: 1, padding: spacing.lg, backgroundColor: colors.background, justifyContent: 'center' },
  title: { color: colors.primary, fontSize: 28, fontWeight: '800', marginBottom: spacing.xs },
  subtitle: { color: colors.muted, marginBottom: spacing.lg },
  error: { color: colors.danger, marginBottom: spacing.md },
  linkButton: { minHeight: 48, alignItems: 'center', justifyContent: 'center' },
  link: { color: colors.primary, fontWeight: '700' },
  demo: { marginTop: spacing.sm, padding: spacing.md, borderRadius: 8, backgroundColor: '#EAF0F7' },
  demoTitle: { color: colors.primary, fontWeight: '800', marginBottom: spacing.xs },
  demoText: { color: colors.text, marginBottom: spacing.xs },
});
