import { useState } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import * as Location from 'expo-location';
import MapView, { Marker } from 'react-native-maps';
import { useForm, Controller } from 'react-hook-form';

import { AppButton } from '../components/AppButton';
import { FormField } from '../components/FormField';
import { reportService } from '../api/reportService';
import { useCreateReport, useWardsAndCategories } from '../hooks/useReports';
import { colors, spacing } from '../theme/theme';
import { DuplicateCandidate } from '../types/reports';

export function NewReportScreen({ onCreated }: { onCreated: (refCode: string) => void }) {
  const [message, setMessage] = useState('');
  const [createdRef, setCreatedRef] = useState('');
  const [latitude, setLatitude] = useState(27.691);
  const [longitude, setLongitude] = useState(85.222);
  const [nearSensitive, setNearSensitive] = useState(false);
  const [photos, setPhotos] = useState<{ uri: string; mimeType: string }[]>([]);
  const [wardId, setWardId] = useState<number | null>(null);
  const [categoryId, setCategoryId] = useState<number | null>(null);
  const [duplicateCandidates, setDuplicateCandidates] = useState<DuplicateCandidate[]>([]);
  const [duplicateChecked, setDuplicateChecked] = useState(false);
  const { wards, categories } = useWardsAndCategories();
  const create = useCreateReport();
  const { control, handleSubmit } = useForm({ defaultValues: { title: '', description: '', address: '' } });

  const useLocation = async () => {
    const permission = await Location.requestForegroundPermissionsAsync();
    if (!permission.granted) { setMessage('Location permission was denied. Adjust the map pin manually.'); return; }
    const position = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced });
    setLatitude(position.coords.latitude); setLongitude(position.coords.longitude);
  };

  const addPhoto = async () => {
    if (photos.length >= 3) { setMessage('At most 3 photos can be attached.'); return; }
    const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permission.granted) { setMessage('Photo permission was denied.'); return; }
    const result = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.8 });
    if (!result.canceled) setPhotos((current) => [...current, { uri: result.assets[0].uri, mimeType: result.assets[0].mimeType ?? 'image/jpeg' }]);
  };

  const submit = handleSubmit(async (values) => {
    setMessage('');
    if (!wardId || !categoryId) { setMessage('Choose a ward and category.'); return; }
    try {
      const input = { category_id: categoryId, ward_id: wardId, title: values.title, description: values.description, latitude, longitude, address: values.address || null, near_sensitive: nearSensitive };
      if (!duplicateChecked) {
        const duplicateResult = await reportService.checkDuplicates(input);
        setDuplicateCandidates(duplicateResult.candidates);
        setDuplicateChecked(true);
        if (duplicateResult.candidates.length > 0) {
          setMessage('Possible duplicates found. Support an existing report or submit a new report.');
          return;
        }
      }
      const report = await create.mutateAsync(input);
      for (const photo of photos) await reportService.uploadPhoto(report.id, photo.uri, photo.mimeType);
      setCreatedRef(report.ref_code);
      onCreated(report.ref_code);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Could not submit report.');
    }
  });

  return (
    <ScrollView style={styles.container} contentContainerStyle={{ padding: spacing.lg }}>
      <Text style={styles.title}>Report an issue</Text>
      <View style={styles.notice}>
        <Text style={styles.noticeTitle}>Before you submit</Text>
        <Text style={styles.noticeText}>Only report civic maintenance issues. This academic prototype is not for emergencies or police dispatch. By submitting, you consent to processing the photo, location and description for this report.</Text>
      </View>
      {createdRef ? (
        <View style={styles.success}>
          <Text style={styles.successTitle}>Report submitted</Text>
          <Text style={styles.successRef}>{createdRef}</Text>
        </View>
      ) : null}
      {categories.isPending || wards.isPending ? <Text style={styles.muted}>Loading sample choices...</Text> : null}
      {categories.isError || wards.isError ? <Text style={styles.error}>Could not load wards or categories.</Text> : null}
      <Text style={styles.label}>Ward</Text>
      <View style={styles.choiceRow}>
        {wards.data?.slice(0, 15).map((ward) => (
          <AppButton key={ward.id} label={`${ward.ward_no} ${ward.name}`} style={wardId === ward.id ? [styles.choice, styles.choiceActive] : styles.choice} onPress={() => setWardId(ward.id)} />
        ))}
      </View>
      <Text style={styles.label}>Category</Text>
      <View style={styles.choiceRow}>
        {categories.data?.map((category) => (
          <AppButton key={category.id} label={category.name} style={categoryId === category.id ? [styles.choice, styles.choiceActive] : styles.choice} onPress={() => setCategoryId(category.id)} />
        ))}
      </View>
      <Controller control={control} name="title" rules={{ required: 'Title is required', minLength: { value: 5, message: 'Use at least 5 characters' } }} render={({ field, fieldState }) => (
        <FormField label="Title" value={field.value} onChangeText={field.onChange} error={fieldState.error?.message} />
      )} />
      <Controller control={control} name="description" rules={{ required: 'Description is required', minLength: { value: 10, message: 'Use at least 10 characters' } }} render={({ field, fieldState }) => (
        <FormField label="Description" value={field.value} onChangeText={field.onChange} multiline numberOfLines={4} error={fieldState.error?.message} />
      )} />
      <Controller control={control} name="address" render={({ field }) => (
        <FormField label="Address (optional)" value={field.value} onChangeText={field.onChange} />
      )} />
      <Text style={styles.label}>Location</Text>
      <MapView
        style={styles.map}
        initialRegion={{ latitude, longitude, latitudeDelta: 0.02, longitudeDelta: 0.02 }}
        onPress={(event) => { setLatitude(event.nativeEvent.coordinate.latitude); setLongitude(event.nativeEvent.coordinate.longitude); }}
      >
        <Marker coordinate={{ latitude, longitude }} draggable onDragEnd={(event) => { setLatitude(event.nativeEvent.coordinate.latitude); setLongitude(event.nativeEvent.coordinate.longitude); }} />
      </MapView>
      <AppButton label="Use my location" onPress={() => void useLocation()} />
      <View style={{ height: spacing.md }} />
      <AppButton label={nearSensitive ? 'Near school/hospital/road: Yes' : 'Near school/hospital/road: No'} onPress={() => setNearSensitive((value) => !value)} />
      <View style={{ height: spacing.md }} />
      <AppButton label={`Add photo (${photos.length}/3)`} onPress={() => void addPhoto()} disabled={photos.length >= 3} />
      {duplicateCandidates.length > 0 ? (
        <View style={styles.duplicates}>
          <Text style={styles.duplicateTitle}>Possible duplicates</Text>
          {duplicateCandidates.map((candidate) => (
            <View key={candidate.report_id} style={styles.duplicateCard}>
              <Text style={styles.duplicateRef}>{candidate.ref_code}</Text>
              <Text style={styles.duplicateText}>{candidate.title}</Text>
              <Text style={styles.duplicateMeta}>Similarity {(candidate.similarity * 100).toFixed(0)}% · {Math.round(candidate.distance_m)} m away</Text>
              <AppButton label="Support this report" onPress={() => {
                setMessage('');
                reportService.support(candidate.report_id).then(() => {
                  setDuplicateCandidates([]);
                  setDuplicateChecked(false);
                  setMessage(`Supported ${candidate.ref_code}.`);
                }).catch(() => setMessage('Could not support the existing report.'));
              }} />
            </View>
          ))}
        </View>
      ) : null}
      {message ? <Text style={styles.error}>{message}</Text> : null}
      <View style={{ height: spacing.md }} />
      <AppButton label={duplicateCandidates.length > 0 ? 'Submit a new report anyway' : 'Check duplicates and submit'} onPress={submit} loading={create.isPending} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  title: { color: colors.primary, fontSize: 24, fontWeight: '800', marginBottom: spacing.md },
  label: { color: colors.text, fontWeight: '700', marginBottom: spacing.sm },
  choiceRow: { flexDirection: 'row', flexWrap: 'wrap', gap: spacing.sm, marginBottom: spacing.md },
  choice: { width: '48%', backgroundColor: colors.muted },
  choiceActive: { backgroundColor: colors.primary },
  map: { height: 220, borderRadius: 12, marginBottom: spacing.md },
  muted: { color: colors.muted, marginBottom: spacing.md },
  error: { color: colors.danger, marginVertical: spacing.md },
  success: { backgroundColor: '#E8F5E9', borderRadius: 12, padding: spacing.md, marginBottom: spacing.md },
  successTitle: { color: colors.success, fontWeight: '800' },
  successRef: { color: colors.text, marginTop: spacing.xs },
  duplicates: { marginTop: spacing.md },
  duplicateTitle: { color: colors.primary, fontSize: 17, fontWeight: '800', marginBottom: spacing.sm },
  duplicateCard: { backgroundColor: colors.surface, borderRadius: 12, borderWidth: 1, borderColor: colors.border, padding: spacing.md, marginBottom: spacing.sm },
  duplicateRef: { color: colors.muted, fontSize: 12 },
  duplicateText: { color: colors.text, fontWeight: '800', marginVertical: spacing.xs },
  duplicateMeta: { color: colors.warning, marginBottom: spacing.sm },
  notice: { backgroundColor: '#FFF7E8', borderRadius: 12, borderWidth: 1, borderColor: '#F3C969', padding: spacing.md, marginBottom: spacing.md },
  noticeTitle: { color: colors.warning, fontWeight: '800', marginBottom: spacing.xs },
  noticeText: { color: colors.text, lineHeight: 20 },
});
