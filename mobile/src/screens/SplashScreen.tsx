import { ActivityIndicator, StyleSheet, Text, View } from 'react-native';

import { colors } from '../theme/theme';

export function SplashScreen() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>Civic Issue</Text>
      <ActivityIndicator color="#FFFFFF" style={{ marginTop: 16 }} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.primary },
  title: { color: '#FFFFFF', fontSize: 30, fontWeight: '800' },
});
