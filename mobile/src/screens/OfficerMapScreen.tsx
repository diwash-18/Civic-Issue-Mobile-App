import { useEffect, useState } from 'react';
import { ActivityIndicator, StyleSheet, Text, View } from 'react-native';
import MapView, { Marker } from 'react-native-maps';

import { useReports } from '../hooks/useReports';
import { reportService } from '../api/reportService';
import { Hotspot } from '../types/reports';
import { colors, spacing } from '../theme/theme';

export function OfficerMapScreen() {
  const query = useReports();
  const reports = query.data?.items ?? [];
  const [hotspots, setHotspots] = useState<Hotspot[]>([]);
  const [loadingHotspots, setLoadingHotspots] = useState(true);

  useEffect(() => {
    reportService.hotspots()
      .then((response) => setHotspots(response.items))
      .catch(() => setHotspots([]))
      .finally(() => setLoadingHotspots(false));
  }, []);
  return (
    <View style={styles.container}>
      {query.isError ? <Text style={styles.error}>Could not load map reports.</Text> : null}
      {loadingHotspots ? <View style={styles.loading}><ActivityIndicator color={colors.primary} /></View> : null}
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
        {hotspots.map((hotspot) => (
          <Marker
            key={`hotspot-${hotspot.cluster_id}`}
            coordinate={{ latitude: hotspot.center_lat, longitude: hotspot.center_lon }}
            title={`Hotspot ${hotspot.cluster_id}`}
            description={`${hotspot.report_count} reports in this cluster`}
            pinColor={colors.danger}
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
  loading: { position: 'absolute', zIndex: 2, right: spacing.md, top: spacing.md, backgroundColor: colors.surface, borderRadius: 20, padding: spacing.sm },
});
