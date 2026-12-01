const MESSAGES = {
  'en-GB': {
    weather: 'WEATHER',
    metro: 'METRO LIVE',
    humidity: 'Humidity {value}%',
    loadingWeather: 'Loading weather…',
    weatherUnavailable: 'Weather temporarily unavailable',
    loadingMetro: 'Loading metro data…',
    metroUnavailable: 'Metro data temporarily unavailable',
    noDepartures: 'No upcoming departures',
    systemOnline: 'System Online',
    systemOffline: 'System Offline · Retrying',
    connecting: 'Connecting…',
    displayOffline: 'Display Offline · Retrying',
    loadingDisplay: 'Loading display configuration…',
    displayUnavailable: 'Display configuration unavailable',
    retrying: 'Retrying every 60 seconds.',
    advertisement: 'ADVERTISEMENT',
    mediaUnavailable: 'Media unavailable',
    mediaRetry: 'The display will retry automatically.',
    noMedia: 'No media assigned',
    noMediaHint: 'Add items to this zone in the Displays tab.'
  },
  'fr-FR': {
    weather: 'MÉTÉO',
    metro: 'MÉTRO EN DIRECT',
    humidity: 'Humidité {value} %',
    loadingWeather: 'Chargement de la météo…',
    weatherUnavailable: 'Météo temporairement indisponible',
    loadingMetro: 'Chargement des prochains départs…',
    metroUnavailable: 'Données métro temporairement indisponibles',
    noDepartures: 'Aucun départ à venir',
    systemOnline: 'Système en ligne',
    systemOffline: 'Système hors ligne · Reconnexion',
    connecting: 'Connexion…',
    displayOffline: 'Écran hors ligne · Reconnexion',
    loadingDisplay: 'Chargement de la configuration…',
    displayUnavailable: 'Configuration de l’écran indisponible',
    retrying: 'Nouvelle tentative toutes les 60 secondes.',
    advertisement: 'PUBLICITÉ',
    mediaUnavailable: 'Média indisponible',
    mediaRetry: 'L’écran réessaiera automatiquement.',
    noMedia: 'Aucun média affecté',
    noMediaHint: 'Ajoutez des éléments à cette zone dans l’onglet Displays.'
  },
  'zh-CN': {
    weather: '天气',
    metro: '地铁实时',
    humidity: '湿度 {value}%',
    loadingWeather: '正在加载天气…',
    weatherUnavailable: '天气数据暂时不可用',
    loadingMetro: '正在加载地铁信息…',
    metroUnavailable: '地铁数据暂时不可用',
    noDepartures: '暂无即将到站班次',
    systemOnline: '系统在线',
    systemOffline: '系统离线 · 正在重试',
    connecting: '正在连接…',
    displayOffline: '屏幕离线 · 正在重试',
    loadingDisplay: '正在加载屏幕配置…',
    displayUnavailable: '屏幕配置不可用',
    retrying: '每 60 秒自动重试。',
    advertisement: '广告',
    mediaUnavailable: '媒体不可用',
    mediaRetry: '屏幕将自动重试。',
    noMedia: '未分配媒体',
    noMediaHint: '请在 Displays 标签页为此区域添加内容。'
  },
  'de-DE': {
    weather: 'WETTER',
    metro: 'METRO LIVE',
    humidity: 'Luftfeuchtigkeit {value} %',
    loadingWeather: 'Wetter wird geladen…',
    weatherUnavailable: 'Wetter vorübergehend nicht verfügbar',
    loadingMetro: 'Abfahrten werden geladen…',
    metroUnavailable: 'Metro-Daten vorübergehend nicht verfügbar',
    noDepartures: 'Keine nächsten Abfahrten',
    systemOnline: 'System online',
    systemOffline: 'System offline · Neuer Versuch',
    connecting: 'Verbinden…',
    displayOffline: 'Display offline · Neuer Versuch',
    loadingDisplay: 'Anzeigekonfiguration wird geladen…',
    displayUnavailable: 'Anzeigekonfiguration nicht verfügbar',
    retrying: 'Alle 60 Sekunden wird erneut versucht.',
    advertisement: 'WERBUNG',
    mediaUnavailable: 'Medium nicht verfügbar',
    mediaRetry: 'Die Anzeige versucht es automatisch erneut.',
    noMedia: 'Keine Medien zugewiesen',
    noMediaHint: 'Fügen Sie im Tab „Displays“ Elemente zu diesem Bereich hinzu.'
  },
  'es-ES': {
    weather: 'EL TIEMPO',
    metro: 'METRO EN DIRECTO',
    humidity: 'Humedad {value} %',
    loadingWeather: 'Cargando el tiempo…',
    weatherUnavailable: 'El tiempo no está disponible temporalmente',
    loadingMetro: 'Cargando datos del metro…',
    metroUnavailable: 'Datos del metro no disponibles temporalmente',
    noDepartures: 'No hay próximas salidas',
    systemOnline: 'Sistema en línea',
    systemOffline: 'Sistema sin conexión · Reintentando',
    connecting: 'Conectando…',
    displayOffline: 'Pantalla sin conexión · Reintentando',
    loadingDisplay: 'Cargando la configuración de la pantalla…',
    displayUnavailable: 'Configuración de pantalla no disponible',
    retrying: 'Reintentando cada 60 segundos.',
    advertisement: 'PUBLICIDAD',
    mediaUnavailable: 'Medio no disponible',
    mediaRetry: 'La pantalla volverá a intentarlo automáticamente.',
    noMedia: 'No hay medios asignados',
    noMediaHint: 'Añade elementos a esta zona en la pestaña Displays.'
  }
};

function tableFor(locale) {
  const value = String(locale || '').toLowerCase();
  if (value.startsWith('fr')) return MESSAGES['fr-FR'];
  if (value.startsWith('zh')) return MESSAGES['zh-CN'];
  if (value.startsWith('de')) return MESSAGES['de-DE'];
  if (value.startsWith('es')) return MESSAGES['es-ES'];
  return MESSAGES['en-GB'];
}

export function t(locale, key, values = {}) {
  const template = tableFor(locale)[key] || MESSAGES['en-GB'][key] || key;
  return template.replace(/\{(\w+)\}/g, (_, name) =>
    values[name] === undefined ? `{${name}}` : String(values[name])
  );
}
