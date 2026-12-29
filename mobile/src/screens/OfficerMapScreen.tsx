import { StyleSheet, Text, View } from 'react-native';
import MapView, { Marker } from 'react-native-maps';

import { useReports } from '../hooks/useReports';
import { colors, spacing } from '../theme/theme';

export function OfficerMapScreen() {
  const query = useReports();
  const reports = query.data?.items ?? [];
  return (
    <View style={styles.container}>
      {query.isError ? <Text style={styles.error}>Could not load map reports.</Text> : null}
      <MapView
        style={styles.map}
        initialRegion={{ latitude: 27.691, longitude: 85.222, latitudeDelta: 0.12, longitudeDelta: 0.12 }}
      >
        {reports.map((report) => (
          <Marker
            key={report.id}
            coordinate={{ latitude: Number(report.latitude), longitude: Number(report.longitude) }}
            title={report.ref_code}
            description={`${report.status} · ${report.priority ?? 'No priority'}`}
          />
        ))}
      </MapView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  map: { flex: 1 },
  error: { color: colors.danger, padding: spacing.md },
});
