import { useState } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, ScrollView, StyleSheet, Text } from 'react-native';
import { useForm, Controller } from 'react-hook-form';

import { AppButton } from '../components/AppButton';
import { FormField } from '../components/FormField';
import { useRegisterMutation } from '../hooks/useAuthMutations';
import { colors, spacing } from '../theme/theme';

interface Props { onLogin: () => void }

export function RegisterScreen({ onLogin }: Props) {
  const [message, setMessage] = useState('');
  const register = useRegisterMutation();
  const { control, handleSubmit } = useForm({ defaultValues: { fullName: '', email: '', phone: '', password: '' } });

  const submit = handleSubmit(async (values) => {
    setMessage('');
    try {
      await register.mutateAsync({ ...values, phone: values.phone || null });
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Registration failed.');
    }
  });

  return (
    <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
        <Text style={styles.title}>Citizen registration</Text>
        <Controller control={control} name="fullName" rules={{ required: 'Full name is required', minLength: { value: 2, message: 'Use at least 2 characters' } }} render={({ field, fieldState }) => (
          <FormField label="Full name" value={field.value} onChangeText={field.onChange} error={fieldState.error?.message} />
        )} />
        <Controller control={control} name="email" rules={{ required: 'Email is required' }} render={({ field, fieldState }) => (
          <FormField label="Email" value={field.value} onChangeText={field.onChange} autoCapitalize="none" keyboardType="email-address" error={fieldState.error?.message} />
        )} />
        <Controller control={control} name="phone" render={({ field }) => (
          <FormField label="Phone (optional)" value={field.value} onChangeText={field.onChange} keyboardType="phone-pad" />
        )} />
        <Controller control={control} name="password" rules={{ required: 'Password is required', minLength: { value: 8, message: 'Use at least 8 characters' } }} render={({ field, fieldState }) => (
          <FormField label="Password" value={field.value} onChangeText={field.onChange} secureTextEntry error={fieldState.error?.message} />
        )} />
        {message ? <Text style={styles.error}>{message}</Text> : null}
        <AppButton label="Create account" onPress={submit} loading={register.isPending} />
        <Pressable accessibilityRole="button" onPress={onLogin} style={styles.linkButton}>
          <Text style={styles.link}>Already have an account?</Text>
        </Pressable>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { flexGrow: 1, padding: spacing.lg, backgroundColor: colors.background, justifyContent: 'center' },
  title: { color: colors.primary, fontSize: 28, fontWeight: '800', marginBottom: spacing.lg },
  error: { color: colors.danger, marginBottom: spacing.md },
  linkButton: { minHeight: 48, alignItems: 'center', justifyContent: 'center' },
  link: { color: colors.primary, fontWeight: '700' },
});
