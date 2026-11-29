// Œil à détection quantique — programme de test en MODE SOLO (v0.1.7, 29/11/2026 : « d 4-6 N », von Neumann, écart n° 4 : ECART-PROTOCOLE-v0.1.7.md ; v0.1.6 : « d V N », écart n° 3 ; v0.1.5 : « d », écart n° 2 ; v0.1.4 : + « carte », diagnostic ; mesures inchangées depuis la v0.1.3 ; écart au protocole n° 1 : ECART-PROTOCOLE-v0.1.3.md)
// Carte : Seeed XIAO ESP32-S3 Sense, hors du pays. Arduino : carte « XIAO_ESP32S3 », PSRAM « OPI PSRAM ».
// Principe : une LED éclaire le capteur à travers un diffuseur, dans une boîte noire. Le nombre de photons reçus
// par chaque pixel fluctue (bruit de grenaille, d'origine quantique) : variance proportionnelle à la moyenne.
// Ce programme ne calcule rien de « quantique » : il MESURE un bruit, le contrôle, et en tire des bits.
// Commandes (moniteur série 115200, fin de ligne « LF ») :
//   p  courbe photon : pour chaque temps de pose, moyenne et variance (différence de 2 images)  -> lignes {"t":"p",...}
//   n  noir : même chose LED éteinte (bruit de lecture seul, témoin)                            -> lignes {"t":"n",...}
//   b  bits : 64 blocs de 256 bits blanchis (SHA-256 de 8 192 bits bruts) + échantillon brut     -> lignes {"t":"b",...}
//   r  témoin : 64 blocs de 256 bits du générateur matériel de l'ESP32 (esp_random)              -> lignes {"t":"r",...}
//   i  réglages et version
//   l  LED allumée 10 s (contrôle à l'œil nu)
//   d [V N]  bits par comparaison de 2 images (écart n° 2) ; variante V 0-3 (écart n° 3) ou 4-6 (von Neumann, écart n° 4) et N blocs -> lignes {"t":"d","var":V,...}
//   carte [N]  image réduite 40 x 30 + pixels saturés par case, LED allumée, pose N (650 par défaut) -> {"t":"c",...}
//   gain N  gain analogique du capteur (0 = minimum) ; pose N  pose du mode bits
// Toutes les lignes sont du JSON (une par ligne) : le PC les enregistre tel quel (voir releve.py).
#include "esp_camera.h"
#include "mbedtls/sha256.h"
#include "esp_random.h"

#define OEIL_VERSION "0.1.7"
#define LED_PIN 2            // D1 du XIAO -> résistance 10 kΩ -> anode de la LED ; cathode -> GND

// Broches caméra du XIAO ESP32-S3 Sense (À VÉRIFIER contre camera_pins.h de l'exemple Seeed « CameraWebServer »)
#define PWDN_GPIO_NUM  -1
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM  10
#define SIOD_GPIO_NUM  40
#define SIOC_GPIO_NUM  39
#define Y9_GPIO_NUM    48
#define Y8_GPIO_NUM    11
#define Y7_GPIO_NUM    12
#define Y6_GPIO_NUM    14
#define Y5_GPIO_NUM    16
#define Y4_GPIO_NUM    18
#define Y3_GPIO_NUM    17
#define Y2_GPIO_NUM    15
#define VSYNC_GPIO_NUM 38
#define HREF_GPIO_NUM  47
#define PCLK_GPIO_NUM  13

static const int POSES[] = {20, 30, 40, 60, 80, 100, 120, 160, 200, 250, 300, 450, 650, 900, 1200};  // 0.1.3 : poses intermédiaires (écart n° 1)   // valeurs aec (unités du capteur)
static int poseBits = 300;                                                       // pose pour le mode bits : à régler d'après « p »
static int gain = 0;                                                             // gain analogique (0 = minimum) : commande « gain N » (0.1.2)
static const int W = 160, H = 120, N = W * H;                                    // QQVGA en niveaux de gris
static uint8_t prev[N];

static bool camInit() {
  camera_config_t c = {};
  c.ledc_channel = LEDC_CHANNEL_0; c.ledc_timer = LEDC_TIMER_0;
  c.pin_d0 = Y2_GPIO_NUM; c.pin_d1 = Y3_GPIO_NUM; c.pin_d2 = Y4_GPIO_NUM; c.pin_d3 = Y5_GPIO_NUM;
  c.pin_d4 = Y6_GPIO_NUM; c.pin_d5 = Y7_GPIO_NUM; c.pin_d6 = Y8_GPIO_NUM; c.pin_d7 = Y9_GPIO_NUM;
  c.pin_xclk = XCLK_GPIO_NUM; c.pin_pclk = PCLK_GPIO_NUM; c.pin_vsync = VSYNC_GPIO_NUM; c.pin_href = HREF_GPIO_NUM;
  c.pin_sccb_sda = SIOD_GPIO_NUM; c.pin_sccb_scl = SIOC_GPIO_NUM; c.pin_pwdn = PWDN_GPIO_NUM; c.pin_reset = RESET_GPIO_NUM;
  c.xclk_freq_hz = 20000000; c.pixel_format = PIXFORMAT_GRAYSCALE; c.frame_size = FRAMESIZE_QQVGA;
  c.fb_count = 1; c.fb_location = CAMERA_FB_IN_PSRAM; c.grab_mode = CAMERA_GRAB_LATEST;
  if (esp_camera_init(&c) != ESP_OK) return false;
  sensor_t *s = esp_camera_sensor_get();
  // Tout automatisme ou traitement d'image coupé : il cacherait ou fabriquerait du bruit.
  s->set_exposure_ctrl(s, 0); s->set_aec2(s, 0); s->set_gain_ctrl(s, 0); s->set_agc_gain(s, 0);
  s->set_whitebal(s, 0); s->set_awb_gain(s, 0); s->set_bpc(s, 0); s->set_wpc(s, 0);
  s->set_raw_gma(s, 0); s->set_lenc(s, 0); s->set_dcw(s, 0); s->set_colorbar(s, 0);
  s->set_brightness(s, 0); s->set_contrast(s, 0); s->set_saturation(s, 0);
  return true;
}

static camera_fb_t *frame(int aec) {
  sensor_t *s = esp_camera_sensor_get(); s->set_aec_value(s, aec);
  for (int k = 0; k < 2; k++) { camera_fb_t *f = esp_camera_fb_get(); if (f) esp_camera_fb_return(f); }   // images de mise en route jetées
  return esp_camera_fb_get();
}

// Moyenne et variance temporelle : var(image1 − image2) / 2 enlève les défauts fixes des pixels.
static void curve(char tag, bool led) {
  digitalWrite(LED_PIN, led ? HIGH : LOW); delay(200);
  for (int aec : POSES) {
    camera_fb_t *a = frame(aec); if (!a || a->len < (size_t)N) { if (a) esp_camera_fb_return(a); continue; }
    memcpy(prev, a->buf, N); esp_camera_fb_return(a);
    camera_fb_t *b = esp_camera_fb_get(); if (!b || b->len < (size_t)N) { if (b) esp_camera_fb_return(b); continue; }
    double s = 0, sd = 0, sd2 = 0; int sat = 0;
    double su = 0, sdu = 0, sd2u = 0; int nu = 0;   // 0.1.3 : pixels « utiles » (ni 0 ni > 249 sur les deux images), écart n° 1
    for (int i = 0; i < N; i++) {
      const int x = prev[i], y = b->buf[i]; s += x + y; const int d = x - y; sd += d; sd2 += (double)d * d; sat += (x >= 250) + (y >= 250);
      if (x > 0 && y > 0 && x < 250 && y < 250) { su += x + y; sdu += d; sd2u += (double)d * d; nu++; }
    }
    esp_camera_fb_return(b);
    const double mean = s / (2.0 * N), md = sd / N, var = (sd2 / N - md * md) / 2.0;
    const double meanu = nu ? su / (2.0 * nu) : 0, mdu = nu ? sdu / nu : 0, varu = nu ? (sd2u / nu - mdu * mdu) / 2.0 : 0;
    Serial.printf("{\"t\":\"%c\",\"ms\":%lu,\"pose\":%d,\"gain\":%d,\"moyenne\":%.3f,\"variance\":%.4f,\"satures\":%d,\"moyenne_u\":%.3f,\"variance_u\":%.4f,\"utiles\":%d}\n",
                  tag, millis(), aec, gain, mean, var, sat, meanu, varu, nu);
  }
  digitalWrite(LED_PIN, LOW);
}

static void hex(const uint8_t *p, int n) { for (int i = 0; i < n; i++) Serial.printf("%02x", p[i]); }

static void bits() {
  digitalWrite(LED_PIN, HIGH); delay(200);
  uint8_t raw[1024]; int nb = 0, block = 0;
  camera_fb_t *f = frame(poseBits);
  const unsigned long t0 = millis();
  while (block < 64) {
    // Garde-fou (0.1.2) : image trop sombre ou trop claire = aucun pixel utilisable, on s'arrête au lieu de boucler sans fin.
    if (millis() - t0 > 20000) { Serial.printf("{\"t\":\"e\",\"erreur\":\"bits : aucun pixel utilisable en 20 s\",\"blocs\":%d,\"bitsBruts\":%d}\n", block, nb); break; }
    if (!f) { f = esp_camera_fb_get(); continue; }
    double s = 0; for (int i = 0; i < N; i++) s += f->buf[i];
    // Bit de poids faible de chaque pixel ; les pixels saturés ou noirs sont sautés (aucun bruit à lire).
    for (int i = 0; i < N && block < 64; i++) {
      const uint8_t v = f->buf[i]; if (v < 8 || v > 247) continue;
      raw[nb >> 3] = (raw[nb >> 3] << 1) | (v & 1); nb++;
      if (nb == 8192) {
        uint8_t out[32]; mbedtls_sha256(raw, sizeof raw, out, 0);
        Serial.printf("{\"t\":\"b\",\"ms\":%lu,\"bloc\":%d,\"pose\":%d,\"moyenne\":%.2f,\"bits\":\"", millis(), block, poseBits, s / N); hex(out, 32);
        Serial.print("\",\"brut64\":\""); hex(raw, 64); Serial.println("\"}");   // 512 bits bruts sur 8 192, pour tester la source avant blanchiment
        nb = 0; block++;
      }
    }
    esp_camera_fb_return(f); f = esp_camera_fb_get();
  }
  if (f) esp_camera_fb_return(f);
  digitalWrite(LED_PIN, LOW);
}

// 0.1.5 — écart au protocole n° 2 : bits par comparaison de deux images successives A et B (A > B -> 1, A < B -> 0,
// égalité sautée), pixels utiles seulement (ni 0 ni >= 250 sur les deux images), dans l'ordre de lecture.
// 0.1.6 — écart n° 3 : variantes V (0 témoin, 1 pixels espacés 1/8 et 1 ligne/2, 2 correction de ligne, 3 correction + 1/4 et 1 ligne/2), N blocs.
// 0.1.7 — écart n° 4 : V4/V5/V6 = von Neumann à l'intérieur de chaque paire d'images (10 -> 1, 01 -> 0, 00/11 jetés) ;
// V4 couples successifs (tous les pixels), V5 couples successifs (1/8, 1 ligne/2), V6 couples (i, i + N/2), moitié haute.
static inline int cmpPix(const uint8_t *A, const uint8_t *B, int i) {   // 1, 0, ou -1 (sauté)
  const int x = A[i], y = B[i];
  if (x == y || x == 0 || y == 0 || x >= 250 || y >= 250) return -1;
  return x > y;
}
static void bits2(int V, int nblocs) {
  if (V < 0 || V > 6) V = 0;
  if (nblocs < 1 || nblocs > 256) nblocs = 64;
  if (V >= 4) {
    digitalWrite(LED_PIN, HIGH); delay(200);
    uint8_t raw[1024]; int nb = 0, block = 0, paires = 0;
    const unsigned long t0 = millis();
    const int pasX = (V == 5) ? 8 : 1, pasY = (V == 5) ? 2 : 1;
    camera_fb_t *a = frame(poseBits);
    while (block < nblocs) {
      if (millis() - t0 > 600000UL) { Serial.printf("{\"t\":\"e\",\"erreur\":\"d : trop lent (10 min)\",\"var\":%d,\"blocs\":%d,\"bitsBruts\":%d}\n", V, block, nb); break; }
      if (!a || a->len < (size_t)N) { if (a) esp_camera_fb_return(a); a = esp_camera_fb_get(); continue; }
      memcpy(prev, a->buf, N); esp_camera_fb_return(a); a = nullptr;
      camera_fb_t *b = esp_camera_fb_get(); if (!b || b->len < (size_t)N) { if (b) esp_camera_fb_return(b); continue; }
      paires++;
      int attente = -1;   // 1er bit du couple en cours (remis à zéro à chaque paire d'images)
      auto pousse = [&](int c1, int c2) {
        if (c1 == c2) return;   // 00 ou 11 : jeté
        raw[nb >> 3] = (raw[nb >> 3] << 1) | (c1 == 1); nb++;
        if (nb == 8192) {
          uint8_t out[32]; mbedtls_sha256(raw, sizeof raw, out, 0);
          Serial.printf("{\"t\":\"d\",\"var\":%d,\"ms\":%lu,\"bloc\":%d,\"pose\":%d,\"gain\":%d,\"paires\":%d,\"bits\":\"", V, millis(), block, poseBits, gain, paires); hex(out, 32);
          Serial.print("\",\"brut64\":\""); hex(raw, 64); Serial.println("\"}");
          nb = 0; block++; paires = 0;
        }
      };
      if (V == 6) {
        for (int i = 0; i < N / 2 && block < nblocs; i++) {
          const int c1 = cmpPix(prev, b->buf, i), c2 = cmpPix(prev, b->buf, i + N / 2);
          if (c1 < 0 || c2 < 0) continue;
          pousse(c1, c2);
        }
      } else {
        for (int yy = 0; yy < H && block < nblocs; yy += pasY)
          for (int xx = 0; xx < W && block < nblocs; xx += pasX) {
            const int c = cmpPix(prev, b->buf, yy * W + xx);
            if (c < 0) continue;
            if (attente < 0) { attente = c; continue; }
            pousse(attente, c); attente = -1;
          }
      }
      esp_camera_fb_return(b);
      a = esp_camera_fb_get();
    }
    if (a) esp_camera_fb_return(a);
    digitalWrite(LED_PIN, LOW);
    return;
  }
  const int pasX = (V == 1) ? 8 : (V == 3) ? 4 : 1, pasY = (V == 1 || V == 3) ? 2 : 1;
  const bool corr = (V == 2 || V == 3);
  digitalWrite(LED_PIN, HIGH); delay(200);
  uint8_t raw[1024]; int nb = 0, block = 0, paires = 0;
  const unsigned long t0 = millis();
  camera_fb_t *a = frame(poseBits);
  while (block < nblocs) {
    if (millis() - t0 > 600000UL) { Serial.printf("{\"t\":\"e\",\"erreur\":\"d : trop lent (10 min)\",\"var\":%d,\"blocs\":%d,\"bitsBruts\":%d}\n", V, block, nb); break; }
    if (!a || a->len < (size_t)N) { if (a) esp_camera_fb_return(a); a = esp_camera_fb_get(); continue; }
    memcpy(prev, a->buf, N); esp_camera_fb_return(a); a = nullptr;
    camera_fb_t *b = esp_camera_fb_get(); if (!b || b->len < (size_t)N) { if (b) esp_camera_fb_return(b); continue; }
    paires++;
    for (int yy = 0; yy < H && block < nblocs; yy += pasY) {
      double m = 0;
      if (corr) {   // différence moyenne de la ligne, sur ses pixels utiles retenus
        long s = 0; int n = 0;
        for (int xx = 0; xx < W; xx += pasX) { const int x = prev[yy * W + xx], y = b->buf[yy * W + xx]; if (x == 0 || y == 0 || x >= 250 || y >= 250) continue; s += x - y; n++; }
        m = n ? (double)s / n : 0;
      }
      for (int xx = 0; xx < W && block < nblocs; xx += pasX) {
        const int x = prev[yy * W + xx], y = b->buf[yy * W + xx];
        if (x == 0 || y == 0 || x >= 250 || y >= 250) continue;
        const double v = (x - y) - m;
        if (v == 0) continue;
        raw[nb >> 3] = (raw[nb >> 3] << 1) | (v > 0); nb++;
        if (nb == 8192) {
          uint8_t out[32]; mbedtls_sha256(raw, sizeof raw, out, 0);
          Serial.printf("{\"t\":\"d\",\"var\":%d,\"ms\":%lu,\"bloc\":%d,\"pose\":%d,\"gain\":%d,\"paires\":%d,\"bits\":\"", V, millis(), block, poseBits, gain, paires); hex(out, 32);
          Serial.print("\",\"brut64\":\""); hex(raw, 64); Serial.println("\"}");
          nb = 0; block++; paires = 0;
        }
      }
    }
    esp_camera_fb_return(b);
    a = esp_camera_fb_get();   // nouvelle paire : nouvelle image A
  }
  if (a) esp_camera_fb_return(a);
  digitalWrite(LED_PIN, LOW);
}

// 0.1.4 — diagnostic seulement (ne change aucune mesure) : image réduite 40 x 30 (moyenne de chaque case de 4 x 4 pixels)
// et nombre de pixels saturés (>= 250) par case, LED allumée, à la pose demandée.
static void carte(int aec) {
  digitalWrite(LED_PIN, HIGH); delay(200);
  camera_fb_t *f = frame(aec);
  if (!f || f->len < (size_t)N) { if (f) esp_camera_fb_return(f); digitalWrite(LED_PIN, LOW); Serial.println("{\"t\":\"e\",\"erreur\":\"carte : pas d'image\"}"); return; }
  Serial.printf("{\"t\":\"c\",\"ms\":%lu,\"pose\":%d,\"gain\":%d,\"w\":40,\"h\":30,\"moy\":[", millis(), aec, gain);
  for (int cy = 0; cy < 30; cy++) for (int cx = 0; cx < 40; cx++) {
    int s = 0; for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) s += f->buf[(cy * 4 + y) * W + cx * 4 + x];
    Serial.printf("%s%d", (cx | cy) ? "," : "", (s + 8) / 16);
  }
  Serial.print("],\"sat\":[");
  for (int cy = 0; cy < 30; cy++) for (int cx = 0; cx < 40; cx++) {
    int n = 0; for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) n += f->buf[(cy * 4 + y) * W + cx * 4 + x] >= 250;
    Serial.printf("%s%d", (cx | cy) ? "," : "", n);
  }
  Serial.println("]}");
  esp_camera_fb_return(f); digitalWrite(LED_PIN, LOW);
}

static void temoin() {
  for (int k = 0; k < 64; k++) { uint8_t o[32]; esp_fill_random(o, 32); Serial.printf("{\"t\":\"r\",\"ms\":%lu,\"bloc\":%d,\"bits\":\"", millis(), k); hex(o, 32); Serial.println("\"}"); }
}

static void info() {
  sensor_t *s = esp_camera_sensor_get();
  Serial.printf("{\"t\":\"i\",\"oeil\":\"%s\",\"capteur\":%d,\"format\":\"gris %dx%d\",\"poseBits\":%d,\"gain\":%d,\"led\":\"GPIO%d + 10 kOhm\",\"blanchiment\":\"SHA-256, 8192 bits bruts -> 256\"}\n",
                OEIL_VERSION, s ? s->id.PID : -1, W, H, poseBits, gain, LED_PIN);
}

void setup() {
  Serial.begin(115200); pinMode(LED_PIN, OUTPUT); digitalWrite(LED_PIN, LOW);
  delay(1500);
  if (!camInit()) { Serial.println("{\"t\":\"e\",\"erreur\":\"caméra non démarrée\"}"); return; }
  info();
}

void loop() {
  if (!Serial.available()) return;
  const String l = Serial.readStringUntil('\n');
  if (l.startsWith("d")) {   // « d » = V0, 64 blocs (comme en 0.1.5) ; « d V N » = variante V, N blocs (0.1.6)
    int V = 0, nbk = 64; if (l.length() > 2) { sscanf(l.c_str() + 1, "%d %d", &V, &nbk); }
    bits2(V, nbk); return;
  }
  if (l.startsWith("carte")) { const int a = l.length() > 6 ? l.substring(6).toInt() : 650; carte(a > 0 ? a : 650); return; }
  if (l.startsWith("gain ")) { gain = l.substring(5).toInt(); sensor_t *s = esp_camera_sensor_get(); if (s) s->set_agc_gain(s, gain); info(); return; }
  // « pose » est testé avant « p » : sinon « pose 300 » lancerait la courbe photon (corrigé en 0.1.1).
  if (l.startsWith("pose ")) { poseBits = l.substring(5).toInt(); info(); }
  else if (l.startsWith("p")) curve('p', true);
  else if (l.startsWith("n")) curve('n', false);
  else if (l.startsWith("b")) bits();
  else if (l.startsWith("r")) temoin();
  else if (l.startsWith("i")) info();
  else if (l.startsWith("l")) { digitalWrite(LED_PIN, HIGH); delay(10000); digitalWrite(LED_PIN, LOW); Serial.println("{\"t\":\"l\",\"led\":\"allumée 10 s\"}"); }   // contrôle à l'œil nu (0.1.2)
}
